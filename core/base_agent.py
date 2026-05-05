"""
基础Agent类 - 所有Agent的抽象基类
"""
import asyncio
import logging
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Optional

from core.models import (
    AgentMessage, AgentType, MessageKind,
    Task, TaskStatus, TaskPriority
)
from core.message_bus import MessageBus

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """Agent 抽象基类"""

    def __init__(self, agent_type: AgentType, bus: MessageBus):
        self.agent_type = agent_type
        self.bus = bus
        self.name = agent_type.value
        self.running = False
        self._task_queue: asyncio.Queue = asyncio.Queue()
        self._active_tasks: dict[str, Task] = {}

    @property
    def capabilities(self) -> list[str]:
        """Agent 能力列表，子类应覆盖"""
        return []

    async def start(self):
        """启动 Agent"""
        self.running = True
        self.bus.register_handler(self.agent_type, self._handle_message)
        await self.bus.start_consuming(self.agent_type)
        logger.info(f"🤖 [{self.name}] Agent 已启动 | 能力: {self.capabilities}")

        # 启动任务处理循环
        asyncio.create_task(self._process_loop())

    async def stop(self):
        """停止 Agent"""
        self.running = False
        logger.info(f"🛑 [{self.name}] Agent 已停止")

    async def _handle_message(self, message: AgentMessage):
        """处理接收到的消息"""
        if message.kind == MessageKind.REQUEST:
            await self._task_queue.put(message)
        elif message.kind == MessageKind.BROADCAST:
            await self.on_broadcast(message)
        elif message.kind == MessageKind.DELEGATION:
            await self._task_queue.put(message)

    async def _process_loop(self):
        """任务处理循环"""
        while self.running:
            try:
                message = await asyncio.wait_for(
                    self._task_queue.get(), timeout=1.0
                )
                await self._process_message(message)
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                logger.error(f"[{self.name}] 处理出错: {e}")

    async def _process_message(self, message: AgentMessage):
        """处理单条消息"""
        task_name = message.payload.get("task", "unknown")
        logger.info(f"🔄 [{self.name}] 执行任务: {task_name}")

        try:
            result = await self.execute(message.payload)
            response = AgentMessage(
                sender=self.agent_type,
                receiver=message.sender,
                kind=MessageKind.RESPONSE,
                task_id=message.task_id,
                payload={"status": "success", "result": result},
                reply_to=message.id
            )
        except Exception as e:
            logger.error(f"❌ [{self.name}] 任务失败: {e}")
            response = AgentMessage(
                sender=self.agent_type,
                receiver=message.sender,
                kind=MessageKind.ERROR,
                task_id=message.task_id,
                payload={"status": "error", "error": str(e)},
                reply_to=message.id
            )

        await self.bus.publish(response)

    @abstractmethod
    async def execute(self, payload: dict) -> dict:
        """执行任务 - 子类必须实现"""
        ...

    async def on_broadcast(self, message: AgentMessage):
        """处理广播消息 - 子类可覆盖"""
        pass

    async def delegate(self, target: AgentType, task: str, data: dict) -> Optional[AgentMessage]:
        """委派任务给其他 Agent"""
        msg = AgentMessage(
            sender=self.agent_type,
            receiver=target,
            kind=MessageKind.DELEGATION,
            payload={"task": task, **data}
        )
        return await self.bus.request(msg, timeout=60)

    async def report_status(self) -> dict:
        """上报状态"""
        return {
            "agent": self.name,
            "running": self.running,
            "active_tasks": len(self._active_tasks),
            "queue_size": self._task_queue.qsize(),
            "capabilities": self.capabilities,
            "timestamp": datetime.utcnow().isoformat()
        }
