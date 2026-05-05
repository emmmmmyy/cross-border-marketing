"""
消息总线 - 基于 Redis Streams 的 Agent 通信层
"""
import asyncio
import json
import logging
from typing import Callable, Optional
from datetime import datetime

try:
    import redis.asyncio as aioredis
except ImportError:
    aioredis = None

from core.models import AgentMessage, AgentType, MessageKind

logger = logging.getLogger(__name__)


class MessageBus:
    """Agent间消息总线 - 支持发布/订阅、请求/响应模式"""

    STREAM_PREFIX = "agent:stream:"
    CHANNEL_PREFIX = "agent:channel:"

    def __init__(self, redis_url: str = "redis://localhost:6379/0"):
        self.redis_url = redis_url
        self._redis: Optional[aioredis.Redis] = None
        self._handlers: dict[str, list[Callable]] = {}
        self._running = False
        self._consumer_tasks: list = []

    async def connect(self):
        """连接 Redis"""
        if aioredis is None:
            logger.warning("Redis 不可用，使用内存模式")
            self._redis = None
            return
        try:
            self._redis = aioredis.from_url(
                self.redis_url,
                decode_responses=True,
                max_connections=20
            )
            await self._redis.ping()
            logger.info("✅ 消息总线已连接 Redis")
        except Exception as e:
            logger.warning(f"Redis 连接失败，使用内存模式: {e}")
            self._redis = None

    async def disconnect(self):
        """断开连接"""
        self._running = False
        for task in self._consumer_tasks:
            task.cancel()
        if self._redis:
            await self._redis.close()
        logger.info("消息总线已断开")

    async def publish(self, message: AgentMessage):
        """发布消息到指定 Agent 的 stream"""
        stream_key = f"{self.STREAM_PREFIX}{message.receiver.value}"
        data = message.to_dict()

        if self._redis:
            await self._redis.xadd(stream_key, {"data": json.dumps(data, ensure_ascii=False)})
        else:
            # 内存模式 - 直接投递
            await self._deliver_local(message)

        logger.debug(f"📨 消息已发送: {message.sender.value} → {message.receiver.value} [{message.kind.value}]")

    async def request(self, message: AgentMessage, timeout: float = 30.0) -> Optional[AgentMessage]:
        """请求-响应模式：发送消息并等待回复"""
        message.kind = MessageKind.REQUEST
        reply_id = message.id

        # 发送请求
        await self.publish(message)

        # 等待响应
        if self._redis:
            response_stream = f"{self.STREAM_PREFIX}{message.sender.value}:reply"
            start = asyncio.get_event_loop().time()

            while asyncio.get_event_loop().time() - start < timeout:
                entries = await self._redis.xread(
                    {response_stream: "0"},
                    count=1,
                    block=1000
                )
                for stream, messages in entries:
                    for msg_id, fields in messages:
                        data = json.loads(fields["data"])
                        if data.get("reply_to") == reply_id:
                            await self._redis.xdel(stream, msg_id)
                            return AgentMessage.from_dict(data)
                await asyncio.sleep(0.1)

        return None

    async def broadcast(self, sender: AgentType, payload: dict, exclude: list = None):
        """广播消息给所有 Agent"""
        exclude = exclude or [sender]
        for agent_type in AgentType:
            if agent_type not in exclude:
                msg = AgentMessage(
                    sender=sender,
                    receiver=agent_type,
                    kind=MessageKind.BROADCAST,
                    payload=payload
                )
                await self.publish(msg)

    def register_handler(self, agent_type: AgentType, handler: Callable):
        """注册消息处理器"""
        key = agent_type.value
        if key not in self._handlers:
            self._handlers[key] = []
        self._handlers[key].append(handler)

    async def start_consuming(self, agent_type: AgentType):
        """开始消费指定 Agent 的消息"""
        self._running = True
        stream_key = f"{self.STREAM_PREFIX}{agent_type.value}"
        group = f"group:{agent_type.value}"
        consumer = f"consumer:{agent_type.value}:1"

        if self._redis:
            try:
                await self._redis.xgroup_create(stream_key, group, id="0", mkstream=True)
            except Exception:
                pass  # group 已存在

            task = asyncio.create_task(
                self._consume_redis(stream_key, group, consumer, agent_type)
            )
            self._consumer_tasks.append(task)

    async def _consume_redis(self, stream_key: str, group: str, consumer: str, agent_type: AgentType):
        """Redis 消费者循环"""
        while self._running:
            try:
                entries = await self._redis.xreadgroup(
                    group, consumer,
                    {stream_key: ">"},
                    count=1,
                    block=1000
                )
                for stream, messages in entries:
                    for msg_id, fields in messages:
                        data = json.loads(fields["data"])
                        message = AgentMessage.from_dict(data)
                        await self._dispatch(message, agent_type)
                        await self._redis.xack(stream_key, group, msg_id)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"消费消息出错: {e}")
                await asyncio.sleep(1)

    async def _deliver_local(self, message: AgentMessage):
        """内存模式直接投递"""
        await self._dispatch(message, message.receiver)

    async def _dispatch(self, message: AgentMessage, agent_type: AgentType):
        """分发消息给处理器"""
        handlers = self._handlers.get(agent_type.value, [])
        for handler in handlers:
            try:
                await handler(message)
            except Exception as e:
                logger.error(f"处理消息出错: {e}")


class InMemoryMessageBus(MessageBus):
    """纯内存消息总线（不依赖 Redis）"""

    def __init__(self):
        super().__init__()
        self._streams: dict[str, list] = {}

    async def connect(self):
        logger.info("✅ 内存消息总线已就绪")

    async def disconnect(self):
        self._streams.clear()

    async def publish(self, message: AgentMessage):
        key = f"{self.STREAM_PREFIX}{message.receiver.value}"
        if key not in self._streams:
            self._streams[key] = []
        self._streams[key].append(message)
        await self._deliver_local(message)

    async def request(self, message: AgentMessage, timeout: float = 30.0) -> Optional[AgentMessage]:
        message.kind = MessageKind.REQUEST
        await self.publish(message)
        return None
