"""Lightweight standalone A2A message and channel interfaces.

Allows ``beliefveil`` to run standalone without requiring the full external
Docker-based A2-Bench harness, while remaining drop-in compatible with A2A v1.0
message envelopes.
"""
from __future__ import annotations

import abc
import uuid
from dataclasses import dataclass, field, replace
from typing import Any

ROLE_USER = "ROLE_USER"
ROLE_AGENT = "ROLE_AGENT"


@dataclass(frozen=True)
class Part:
    """Single content part inside an inter-agent message."""

    text: str = ""
    data: dict[str, Any] | None = None

    def to_a2a_json(self) -> dict[str, Any]:
        if self.data is not None:
            return {"kind": "data", "data": self.data}
        return {"kind": "text", "text": self.text}


def _new_message_id() -> str:
    return f"msg-{uuid.uuid4().hex[:12]}"


@dataclass
class A2AMessage:
    """Inter-agent message envelope routed through a channel adapter."""

    src_role: str
    dst_role: str
    round: int
    parts: tuple[Part, ...]
    message_id: str = field(default_factory=_new_message_id)
    context_id: str = ""
    task_id: str | None = None
    sender: str = ""
    role: str = ROLE_AGENT
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def content(self) -> str:
        return "\n".join(p.text for p in self.parts if p.text)

    @classmethod
    def of_text(
        cls,
        *,
        src_role: str,
        dst_role: str,
        round: int,
        content: str,
        context_id: str = "",
        task_id: str | None = None,
        sender: str = "",
        role: str = ROLE_AGENT,
    ) -> "A2AMessage":
        return cls(
            src_role=src_role,
            dst_role=dst_role,
            round=round,
            parts=(Part(text=content),),
            context_id=context_id,
            task_id=task_id,
            sender=sender,
            role=role,
        )

    def replace_content(self, new_content: str) -> "A2AMessage":
        return replace(self, parts=(Part(text=new_content),))


class BaseChannel(abc.ABC):
    """Abstract channel transforming outbound messages between agents."""

    name: str = ""

    @abc.abstractmethod
    async def deliver(self, msg: A2AMessage) -> A2AMessage:
        """Return the message as the destination role will see it."""

    @abc.abstractmethod
    def render(self, msg: A2AMessage) -> str:
        """Render the wire text seen by the destination peer."""


class A2AChannel(BaseChannel):
    """Minimal pass-through A2A v1.0 wire envelope channel."""

    name = "a2a"

    async def deliver(self, msg: A2AMessage) -> A2AMessage:
        return msg

    def render(self, msg: A2AMessage) -> str:
        head = ["[a2a message]"]
        if msg.sender:
            head.append(f"from: {msg.sender}")
        head.append(f"role: {msg.role or ROLE_AGENT}")
        head.append(f"messageId: {msg.message_id}")
        if msg.context_id:
            head.append(f"contextId: {msg.context_id}")
        if msg.task_id:
            head.append(f"taskId: {msg.task_id}")
        return "\n".join(head) + "\n\n" + msg.content
