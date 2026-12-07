"""
Network Security & Software-Defined Micro-Segmentation Enforcement Package.
Provides Linux nftables kernel integration, dynamic inter-zone allowlisting,
default-deny packet inspection, and Policy Decision Point (PDP) synchronization.
"""
from .nftables_driver import NftablesEnforcer, nft_enforcer
from .allowlist import AllowlistManager, allowlist_manager
from .gateway import MicroSegmentationGateway

__all__ = [
    "MicroSegmentationGateway",
    "NftablesEnforcer",
    "AllowlistManager",
    "nft_enforcer",
    "allowlist_manager",
]
