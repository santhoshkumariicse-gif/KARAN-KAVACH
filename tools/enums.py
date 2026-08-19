from enum import Enum


class ScannerType(str, Enum):
    SAST = "SAST"
    DAST = "DAST"
    DEPENDENCY = "DEPENDENCY"
    SBOM = "SBOM"
    SECRET = "SECRET"
    FUZZER = "FUZZER"
    CONFIGURATION = "CONFIGURATION"
