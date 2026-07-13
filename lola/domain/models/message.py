"""
Message Model

Defines the Message entity used for conversations between user and AI.
"""

from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List, Dict, Any
import uuid


class MessageRole(Enum):
    """
    Enumeration of possible message roles in a conversation.
    
    Members:
        USER: Message from the user
        ASSISTANT: Message from the AI assistant
        SYSTEM: System-level instruction or context message
        TOOL: Message from a tool or function call result
    """
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"
    TOOL = "tool"


@dataclass
class Message:
    """
    Represents a single message in a conversation.
    
    This is the fundamental unit of communication in LOLA's conversation system.
    Each message contains content, metadata, and optional attachments.
    
    Attributes:
        id: Unique identifier for the message
        role: The role of the message sender (user, assistant, system, tool)
        content: The text content of the message
        timestamp: When the message was created
        conversation_id: ID of the parent conversation
        metadata: Additional structured data about the message
        attachments: List of file paths or data references
        token_count: Number of tokens in the message (for LLM context management)
        
    Example:
        >>> msg = Message(
        ...     role=MessageRole.USER,
        ...     content="What's the weather today?",
        ...     conversation_id="conv_123"
        ... )
        >>> print(msg.content)
        "What's the weather today?"
    """
    
    role: MessageRole
    content: str
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = field(default_factory=datetime.now)
    conversation_id: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    attachments: List[str] = field(default_factory=list)
    token_count: Optional[int] = None
    
    def __post_init__(self):
        """Validate and normalize message data after initialization."""
        # Convert string role to MessageRole if needed
        if isinstance(self.role, str):
            self.role = MessageRole(self.role.lower())
        
        # Ensure content is a string
        if not isinstance(self.content, str):
            self.content = str(self.content)
    
    @classmethod
    def user(cls, content: str, conversation_id: Optional[str] = None, 
             **kwargs) -> "Message":
        """
        Create a user message.
        
        Args:
            content: Message content
            conversation_id: Optional conversation ID
            **kwargs: Additional arguments passed to Message constructor
            
        Returns:
            Message with USER role
        """
        return cls(
            role=MessageRole.USER,
            content=content,
            conversation_id=conversation_id,
            **kwargs
        )
    
    @classmethod
    def assistant(cls, content: str, conversation_id: Optional[str] = None,
                  **kwargs) -> "Message":
        """
        Create an assistant message.
        
        Args:
            content: Message content
            conversation_id: Optional conversation ID
            **kwargs: Additional arguments passed to Message constructor
            
        Returns:
            Message with ASSISTANT role
        """
        return cls(
            role=MessageRole.ASSISTANT,
            content=content,
            conversation_id=conversation_id,
            **kwargs
        )
    
    @classmethod
    def system(cls, content: str, conversation_id: Optional[str] = None,
               **kwargs) -> "Message":
        """
        Create a system message.
        
        Args:
            content: Message content
            conversation_id: Optional conversation ID
            **kwargs: Additional arguments passed to Message constructor
            
        Returns:
            Message with SYSTEM role
        """
        return cls(
            role=MessageRole.SYSTEM,
            content=content,
            conversation_id=conversation_id,
            **kwargs
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert message to dictionary format.
        
        Returns:
            Dictionary representation of the message
        """
        return {
            "id": self.id,
            "role": self.role.value,
            "content": self.content,
            "timestamp": self.timestamp.isoformat(),
            "conversation_id": self.conversation_id,
            "metadata": self.metadata,
            "attachments": self.attachments,
            "token_count": self.token_count,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Message":
        """
        Create a Message from a dictionary.
        
        Args:
            data: Dictionary containing message data
            
        Returns:
            Message instance
        """
        # Parse timestamp if it's a string
        if "timestamp" in data and isinstance(data["timestamp"], str):
            data["timestamp"] = datetime.fromisoformat(data["timestamp"])
        
        # Parse role if it's a string
        if "role" in data and isinstance(data["role"], str):
            data["role"] = MessageRole(data["role"])
        
        return cls(**data)
    
    def __len__(self) -> int:
        """Return the length of the message content."""
        return len(self.content)
    
    def __str__(self) -> str:
        """Return a string representation of the message."""
        return f"{self.role.value.capitalize()}: {self.content[:100]}..."
    
    def __repr__(self) -> str:
        """Return a detailed string representation."""
        return (
            f"Message(id={self.id[:8]}..., role={self.role.value}, "
            f"content_length={len(self.content)})"
        )
