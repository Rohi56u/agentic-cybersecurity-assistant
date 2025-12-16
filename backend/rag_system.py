"""RAG (Retrieval-Augmented Generation) system for cybersecurity knowledge base."""

import os
from typing import Optional
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma, FAISS
from langchain.schema import Document
from config import settings


class RAGSystem:
    """Manages knowledge base retrieval and augmented generation."""

    def __init__(self):
        """Initialize the RAG system with vector database."""
        self.embeddings = OpenAIEmbeddings(api_key=settings.openai_api_key)
        self.vector_store = self._initialize_vector_store()
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            separators=["\n\n", "\n", " ", ""]
        )

    def _initialize_vector_store(self):
        """Initialize the vector store based on configuration."""
        os.makedirs(settings.vector_db_path, exist_ok=True)

        if settings.vector_db_type == "chroma":
            return Chroma(
                embedding_function=self.embeddings,
                persist_directory=settings.vector_db_path,
                collection_name="cybersecurity_kb"
            )
        elif settings.vector_db_type == "faiss":
            try:
                return FAISS.load_local(
                    settings.vector_db_path,
                    self.embeddings,
                    allow_dangerous_deserialization=True
                )
            except Exception:
                # Create empty FAISS index if it doesn't exist
                return None
        else:
            raise ValueError(f"Unsupported vector database type: {settings.vector_db_type}")

    def add_documents(self, documents: list[str], metadata: Optional[list[dict]] = None) -> None:
        """Add documents to the knowledge base."""
        docs = []
        for i, doc in enumerate(documents):
            chunks = self.text_splitter.split_text(doc)
            for chunk in chunks:
                meta = metadata[i] if metadata else {}
                docs.append(Document(page_content=chunk, metadata=meta))

        if self.vector_store is None:
            # Initialize FAISS with first batch
            self.vector_store = FAISS.from_documents(
                docs,
                self.embeddings
            )
        else:
            self.vector_store.add_documents(docs)

        # Persist the vector store
        if settings.vector_db_type == "chroma":
            self.vector_store.persist()
        elif settings.vector_db_type == "faiss":
            self.vector_store.save_local(settings.vector_db_path)

    def retrieve(self, query: str, k: int = 5) -> list[Document]:
        """Retrieve relevant documents from the knowledge base."""
        if self.vector_store is None:
            return []

        return self.vector_store.similarity_search(query, k=k)

    def retrieve_with_scores(self, query: str, k: int = 5) -> list[tuple[Document, float]]:
        """Retrieve documents with similarity scores."""
        if self.vector_store is None:
            return []

        return self.vector_store.similarity_search_with_score(query, k=k)

    def get_retriever(self, k: int = 5):
        """Get a retriever object for use with LangChain agents."""
        if self.vector_store is None:
            raise ValueError("Vector store not initialized")
        return self.vector_store.as_retriever(search_kwargs={"k": k})


# Cybersecurity knowledge base content
CYBERSECURITY_KNOWLEDGE_BASE = [
    """
    OWASP Top 10 Web Application Security Risks (2021):
    1. Broken Access Control - Allows attackers to act as other users or access unauthorized functionality
    2. Cryptographic Failures - Sensitive data exposed due to weak encryption or missing encryption
    3. Injection - SQL injection, OS command injection, LDAP injection attacks
    4. Insecure Design - Missing security controls in application design
    5. Security Misconfiguration - Unpatched systems, default credentials, unnecessary services
    6. Vulnerable and Outdated Components - Using libraries with known vulnerabilities
    7. Authentication Failures - Weak password policies, session management issues
    8. Software and Data Integrity Failures - Insecure CI/CD pipelines, malicious dependencies
    9. Logging and Monitoring Failures - Insufficient logging of security events
    10. Server-Side Request Forgery (SSRF) - Forcing server to make requests to unintended locations
    """,
    """
    Common Malware Types and Detection:
    - Viruses: Self-replicating code that attaches to legitimate programs
    - Worms: Self-propagating malware that spreads without user interaction
    - Trojans: Malware disguised as legitimate software
    - Ransomware: Encrypts files and demands payment for decryption
    - Spyware: Monitors user activity and steals information
    - Adware: Displays unwanted advertisements
    - Rootkits: Provides unauthorized admin access
    Detection methods: Signature-based detection, heuristic analysis, behavioral monitoring, sandboxing
    """,
    """
    Incident Response Process:
    1. Preparation: Establish IR team, tools, and procedures
    2. Detection and Analysis: Identify and confirm security incidents
    3. Containment: Stop the attack and prevent further damage
    4. Eradication: Remove malware and close vulnerabilities
    5. Recovery: Restore systems to normal operations
    6. Post-Incident: Conduct lessons learned and improve processes
    Key metrics: MTTR (Mean Time To Respond), MTTD (Mean Time To Detect)
    """,
    """
    Network Security Best Practices:
    - Implement defense in depth with multiple security layers
    - Use firewalls to control traffic between networks
    - Deploy intrusion detection systems (IDS) and intrusion prevention systems (IPS)
    - Segment networks to limit lateral movement
    - Implement VPNs for secure remote access
    - Monitor network traffic for anomalies
    - Use SSL/TLS for encrypted communications
    - Implement DDoS protection mechanisms
    - Regular vulnerability scanning and penetration testing
    """,
    """
    Phishing and Social Engineering:
    - Phishing: Fraudulent emails or messages to trick users into revealing information
    - Spear phishing: Targeted phishing attacks against specific individuals
    - Whaling: Phishing attacks targeting high-level executives
    - Vishing: Voice phishing using phone calls
    - Pretexting: Creating false scenarios to extract information
    Prevention: User training, email filtering, multi-factor authentication, security awareness
    """,
    """
    Cryptography and Encryption:
    - Symmetric encryption: Same key for encryption and decryption (AES, DES)
    - Asymmetric encryption: Different keys for encryption and decryption (RSA, ECC)
    - Hash functions: One-way functions for data integrity (SHA-256, MD5)
    - Digital signatures: Verify authenticity and non-repudiation
    - SSL/TLS: Secure communication protocols for web traffic
    - Key management: Secure generation, storage, and rotation of cryptographic keys
    """,
    """
    Vulnerability Assessment and Penetration Testing:
    - Vulnerability scanning: Automated tools to identify known vulnerabilities
    - Penetration testing: Authorized simulated attacks to test security
    - Common vulnerabilities: Buffer overflows, SQL injection, XSS, CSRF
    - CVSS scores: Common Vulnerability Scoring System for severity assessment
    - Remediation: Patching, configuration changes, code fixes
    - Compliance: Meeting regulatory requirements like PCI-DSS, HIPAA, GDPR
    """,
    """
    Cloud Security:
    - Shared responsibility model: Cloud provider and customer responsibilities
    - Identity and access management: Control who can access cloud resources
    - Data encryption: Protect data in transit and at rest
    - Network security: VPCs, security groups, network ACLs
    - Compliance: Meeting cloud-specific compliance requirements
    - Monitoring and logging: CloudTrail, CloudWatch for AWS
    - Container security: Securing Docker and Kubernetes deployments
    """,
    """
    Endpoint Security:
    - Antivirus and anti-malware software
    - Host-based firewalls
    - Endpoint Detection and Response (EDR)
    - Device encryption
    - Patch management
    - Application whitelisting
    - USB and removable media controls
    - Mobile device management (MDM)
    """,
    """
    Security Compliance and Standards:
    - ISO 27001: Information security management system
    - NIST Cybersecurity Framework: Guidelines for managing cybersecurity risk
    - PCI-DSS: Payment Card Industry Data Security Standard
    - HIPAA: Health Insurance Portability and Accountability Act
    - GDPR: General Data Protection Regulation
    - SOC 2: Service Organization Control framework
    - CIS Controls: Best practices for cybersecurity
    """
]


def initialize_knowledge_base() -> RAGSystem:
    """Initialize the RAG system with cybersecurity knowledge base."""
    rag_system = RAGSystem()

    # Add knowledge base documents
    metadata = [
        {"source": "owasp", "category": "web_security"},
        {"source": "malware", "category": "threat_intelligence"},
        {"source": "incident_response", "category": "ir_process"},
        {"source": "network_security", "category": "best_practices"},
        {"source": "social_engineering", "category": "threat_intelligence"},
        {"source": "cryptography", "category": "security_controls"},
        {"source": "vulnerability_assessment", "category": "testing"},
        {"source": "cloud_security", "category": "infrastructure"},
        {"source": "endpoint_security", "category": "security_controls"},
        {"source": "compliance", "category": "standards"},
    ]

    rag_system.add_documents(CYBERSECURITY_KNOWLEDGE_BASE, metadata)
    return rag_system
