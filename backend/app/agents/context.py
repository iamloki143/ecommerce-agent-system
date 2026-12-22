
from dataclasses import dataclass


@dataclass
class TechStoreContext:
    """
    Stores trusted information about the
    currently authenticated TechStore user.
    """

    user_id: int
    role: str
