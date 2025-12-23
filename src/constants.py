from enum import StrEnum


class UserInterface(StrEnum):
    SLACK = "slack"
    CLI = "cli"
    WEB = "web"

    @classmethod
    def list_all(cls):
        return ", ".join(cls)


class UserRequestStatus(StrEnum):
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

    @classmethod
    def list_all(cls):
        return ", ".join(cls)


class UserRequestSeverity(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

    @classmethod
    def list_all(cls):
        return ", ".join(cls)


class Domain(StrEnum):
    OFFER_RANK = "offer_rank"
    EXIT_CLICK = "exit_click"
    PAYMENT = "payment"
    UNKNOWN = "unknown"

    @property
    def description(self) -> str:
        """Get a description for this domain."""
        descriptions = {
            self.OFFER_RANK: "Defines offer sorting and defines click prices for offers",
            self.EXIT_CLICK: "Filters and sends exit clicks for charging and send statistics to GTM",
            self.PAYMENT: "Handles invoicing and charging for different services, manages credit balance, connects to ERP",
            self.UNKNOWN: "If no other is chosen",
        }
        return descriptions[self]

    @classmethod
    def list_with_descriptions(cls) -> str:
        """Get all domains with their descriptions."""
        return "; ".join([f"{domain.value}: {domain.description}" for domain in cls])

    @classmethod
    def list_all(cls):
        return ", ".join(cls)


class Tool(StrEnum):
    CONFLUENCE_RETRIEVAL = "confluence_retrieval"
    OOR_REST_API = "oor_rest_api"


PPC_DEVS = ["Lukas Kotatko", "Samuel Kopecký", "Filip Macek", "Martina Divinová"]
