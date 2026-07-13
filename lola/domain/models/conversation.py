"""
Conversation Model

Defines the Conversation entity for managing multi-turn dialogues.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List, Dict, Any
import uuid

from .message import Message, MessageRole


@dataclass
class Conversation:
    """
    Represents a conversation session between user and AI.
    
    A conversation contains a sequence of messages and metadata
    about the interaction session.
    
    Attributes:
        id: Unique identifier for the conversation
        title: Human-readable title for the conversation
        messages: List of messages in the conversation
        created_at: When the conversation was started
        updated_at: Last update timestamp
        metadata: Additional conversation metadata
        is_active: Whether the conversation is currently active
        
    Example:
        >>> conv = Conversation(title="Weather Questions")
        >>> conv.add_message(Message.user("What's the weather?"))
        >>> conv.add_message(Message.assistant("It's sunny today."))
        >>> print(conv.message_count)
        2
    """
    
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    title: str = "New Conversation"
    messages: List[Message] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)
    is_active: bool = True
    
    @property
    def message_count(self) -> int:
        """Get the total number of messages in the conversation."""
        return len(self.messages)
    
    @property
    def last_message(self) -> Optional[Message]:
        """Get the most recent message, or None if empty."""
        return self.messages[-1] if self.messages else None
    
    @property
    def first_user_message(self) -> Optional[Message]:
        """Get the first user message in the conversation."""
        for msg in self.messages:
            if msg.role == MessageRole.USER:
                return msg
        return None
    
    def add_message(self, message: Message) -> None:
        """
        Add a message to the conversation.
        
        Args:
            message: Message to add
            
        Note:
            Automatically updates the conversation's updated_at timestamp
            and sets the message's conversation_id.
        """
        message.conversation_id = self.id
        self.messages.append(message)
        self.updated_at = datetime.now()
        
        # Auto-generate title from first user message if default title
        if self.title == "New Conversation" and message.role == MessageRole.USER:
            # Use first 50 characters of first user message as title
            preview = message.content[:50].replace('\n', ' ')
            self.title = f"{preview}..." if len(message.content) > 50 else preview
    
    def add_user_message(self, content: str, **kwargs) -> Message:
        """
        Convenience method to add a user message.
        
        Args:
            content: Message content
            **kwargs: Additional arguments for Message constructor
            
        Returns:
            The created Message instance
        """
        message = Message.user(content, conversation_id=self.id, **kwargs)
        self.add_message(message)
        return message
    
    def add_assistant_message(self, content: str, **kwargs) -> Message:
        """
        Convenience method to add an assistant message.
        
        Args:
            content: Message content
            **kwargs: Additional arguments for Message constructor
            
        Returns:
            The created Message instance
        """
        message = Message.assistant(content, conversation_id=self.id, **kwargs)
        self.add_message(message)
        return message
    
    def get_messages(self, limit: Optional[int] = None,
                     roles: Optional[List[MessageRole]] = None) -> List[Message]:
        """
        Get messages from the conversation with optional filtering.
        
        Args:
            limit: Maximum number of messages to return (from most recent)
            roles: Filter by specific message roles
            
        Returns:
            List of filtered messages
        """
        filtered = self.messages
        
        if roles:
            filtered = [m for m in filtered if m.role in roles]
        
        if limit:
            filtered = filtered[-limit:]
        
        return filtered
    
    def clear_messages(self) -> None:
        """Remove all messages from the conversation."""
        self.messages.clear()
        self.updated_at = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert conversation to dictionary format.
        
        Returns:
            Dictionary representation of the conversation
        """
        return {
            "id": self.id,
            "title": self.title,
            "messages": [msg.to_dict() for msg in self.messages],
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "metadata": self.metadata,
            "is_active": self.is_active,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Conversation":
        """
        Create a Conversation from a dictionary.
        
        Args:
            data: Dictionary containing conversation data
            
        Returns:
            Conversation instance
        """
        # Parse timestamps
        if "created_at" in data and isinstance(data["created_at"], str):
            data["created_at"] = datetime.fromisoformat(data["created_at"])
        if "updated_at" in data and isinstance(data["updated_at"], str):
            data["updated_at"] = datetime.fromisoformat(data["updated_at"])
        
        # Parse messages
        if "messages" in data:
            data["messages"] = [
                Message.from_dict(msg_data) for msg_data in data["messages"]
            ]
        
        return cls(**data)
    
    def __len__(self) -> int:
        """Return the number of messages in the conversation."""
        return self.message_count
    
    def __str__(self) -> str:
        """Return a string representation of the conversation."""
        return f"Conversation('{self.title}', {self.message_count} messages)"
    
    def __repr__(self) -> str:
        """Return a detailed string representation."""
        return (
            f"Conversation(id={self.id[:8]}..., title='{self.title}', "
            f"messages={self.message_count})"
        )
