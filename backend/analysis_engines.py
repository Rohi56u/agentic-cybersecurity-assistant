"""Analysis engines for file, URL, and log security analysis."""

import hashlib
import json
from typing import Optional
from datetime import datetime
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage
from config import settings


class FileAnalyzer:
    """Analyzes uploaded files for security threats."""

    def __init__(self):
        """Initialize the file analyzer."""
        self.llm = ChatOpenAI(
            api_key=settings.openai_api_key,
            model=settings.llm_model,
            temperature=0.3
        )

    def analyze_file(self, file_path: str, file_content: str) -> dict:
        """Analyze a file for security threats."""
        file_hash = hashlib.sha256(file_content.encode()).hexdigest()
        file_size = len(file_content)

        # Perform basic analysis
        basic_analysis = self._basic_file_analysis(file_path, file_content)

        # Use LLM for deeper analysis
        llm_analysis = self._llm_file_analysis(file_path, file_content)

        return {
            "file_name": file_path,
            "file_hash": file_hash,
            "file_size": file_size,
            "timestamp": datetime.now().isoformat(),
            "basic_analysis": basic_analysis,
            "llm_analysis": llm_analysis,
            "risk_score": self._calculate_risk_score(basic_analysis, llm_analysis),
            "recommendations": self._generate_recommendations(basic_analysis, llm_analysis)
        }

    def _basic_file_analysis(self, file_path: str, content: str) -> dict:
        """Perform basic file analysis."""
        suspicious_patterns = {
            "script_tags": content.count("<script"),
            "sql_keywords": sum(1 for keyword in ["DROP", "DELETE", "INSERT", "UPDATE"] if keyword in content.upper()),
            "command_execution": sum(1 for cmd in ["exec(", "system(", "os.system", "subprocess"] if cmd in content),
            "credential_patterns": sum(1 for pattern in ["password", "api_key", "secret", "token"] if pattern.lower() in content.lower()),
            "suspicious_urls": content.count("http://") + content.count("https://"),
        }

        return {
            "suspicious_patterns": suspicious_patterns,
            "total_lines": len(content.split("\n")),
            "file_extension": file_path.split(".")[-1] if "." in file_path else "unknown"
        }

    def _llm_file_analysis(self, file_path: str, content: str) -> str:
        """Use LLM for deeper file analysis."""
        # Truncate content if too long
        truncated_content = content[:2000] if len(content) > 2000 else content

        prompt = f"""Analyze the following file for security threats and vulnerabilities:

File: {file_path}
Content (first 2000 chars):
{truncated_content}

Provide analysis in JSON format with fields: threats_found (list), severity_level (low/medium/high/critical), and analysis_summary."""

        response = self.llm.invoke([HumanMessage(content=prompt)])
        return response.content

    def _calculate_risk_score(self, basic: dict, llm_analysis: str) -> int:
        """Calculate overall risk score (0-100)."""
        score = 0

        # Score based on suspicious patterns
        patterns = basic.get("suspicious_patterns", {})
        score += min(patterns.get("script_tags", 0) * 5, 20)
        score += min(patterns.get("sql_keywords", 0) * 10, 20)
        score += min(patterns.get("command_execution", 0) * 15, 20)
        score += min(patterns.get("credential_patterns", 0) * 8, 20)

        # Score based on LLM analysis
        if "critical" in llm_analysis.lower():
            score += 20
        elif "high" in llm_analysis.lower():
            score += 10

        return min(score, 100)

    def _generate_recommendations(self, basic: dict, llm_analysis: str) -> list[str]:
        """Generate recommendations based on analysis."""
        recommendations = []

        patterns = basic.get("suspicious_patterns", {})
        if patterns.get("script_tags", 0) > 0:
            recommendations.append("Remove or review embedded scripts")
        if patterns.get("sql_keywords", 0) > 0:
            recommendations.append("Check for SQL injection vulnerabilities")
        if patterns.get("command_execution", 0) > 0:
            recommendations.append("Review command execution patterns for security risks")
        if patterns.get("credential_patterns", 0) > 0:
            recommendations.append("Ensure credentials are not hardcoded in files")

        return recommendations


class URLAnalyzer:
    """Analyzes URLs for security threats."""

    def __init__(self):
        """Initialize the URL analyzer."""
        self.llm = ChatOpenAI(
            api_key=settings.openai_api_key,
            model=settings.llm_model,
            temperature=0.3
        )

    def analyze_url(self, url: str) -> dict:
        """Analyze a URL for security threats."""
        basic_analysis = self._basic_url_analysis(url)
        llm_analysis = self._llm_url_analysis(url)

        return {
            "url": url,
            "timestamp": datetime.now().isoformat(),
            "basic_analysis": basic_analysis,
            "llm_analysis": llm_analysis,
            "risk_score": self._calculate_risk_score(basic_analysis, llm_analysis),
            "recommendations": self._generate_recommendations(basic_analysis, llm_analysis)
        }

    def _basic_url_analysis(self, url: str) -> dict:
        """Perform basic URL analysis."""
        suspicious_indicators = {
            "uses_http": url.startswith("http://"),
            "suspicious_domain": any(keyword in url.lower() for keyword in ["bit.ly", "tinyurl", "short.link"]),
            "suspicious_keywords": any(keyword in url.lower() for keyword in ["admin", "login", "verify", "confirm", "update"]),
            "excessive_subdomains": url.count(".") > 4,
            "ip_address": self._is_ip_address(url),
            "long_url": len(url) > 100,
        }

        return {
            "suspicious_indicators": suspicious_indicators,
            "domain": self._extract_domain(url),
            "path": self._extract_path(url)
        }

    def _llm_url_analysis(self, url: str) -> str:
        """Use LLM for deeper URL analysis."""
        prompt = f"""Analyze the following URL for phishing, malware, and reputation risks:

URL: {url}

Provide analysis in JSON format with fields: phishing_risk (low/medium/high), malware_risk (low/medium/high), reputation_score (1-10), and analysis_summary."""

        response = self.llm.invoke([HumanMessage(content=prompt)])
        return response.content

    def _calculate_risk_score(self, basic: dict, llm_analysis: str) -> int:
        """Calculate overall risk score (0-100)."""
        score = 0

        indicators = basic.get("suspicious_indicators", {})
        if indicators.get("uses_http"):
            score += 10
        if indicators.get("suspicious_domain"):
            score += 20
        if indicators.get("suspicious_keywords"):
            score += 15
        if indicators.get("excessive_subdomains"):
            score += 10
        if indicators.get("ip_address"):
            score += 15
        if indicators.get("long_url"):
            score += 5

        # Score based on LLM analysis
        if "high" in llm_analysis.lower():
            score += 20
        elif "medium" in llm_analysis.lower():
            score += 10

        return min(score, 100)

    def _generate_recommendations(self, basic: dict, llm_analysis: str) -> list[str]:
        """Generate recommendations based on analysis."""
        recommendations = []

        indicators = basic.get("suspicious_indicators", {})
        if indicators.get("uses_http"):
            recommendations.append("URL uses unencrypted HTTP - use HTTPS instead")
        if indicators.get("suspicious_domain"):
            recommendations.append("URL uses URL shortener service - verify destination before clicking")
        if indicators.get("suspicious_keywords"):
            recommendations.append("URL contains suspicious keywords - may be phishing attempt")
        if indicators.get("ip_address"):
            recommendations.append("URL uses IP address instead of domain - verify legitimacy")

        return recommendations

    @staticmethod
    def _extract_domain(url: str) -> str:
        """Extract domain from URL."""
        try:
            from urllib.parse import urlparse
            parsed = urlparse(url)
            return parsed.netloc
        except:
            return "unknown"

    @staticmethod
    def _extract_path(url: str) -> str:
        """Extract path from URL."""
        try:
            from urllib.parse import urlparse
            parsed = urlparse(url)
            return parsed.path
        except:
            return "unknown"

    @staticmethod
    def _is_ip_address(url: str) -> bool:
        """Check if URL contains IP address."""
        import re
        ip_pattern = r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}'
        return bool(re.search(ip_pattern, url))


class LogAnalyzer:
    """Analyzes system logs for security incidents."""

    def __init__(self):
        """Initialize the log analyzer."""
        self.llm = ChatOpenAI(
            api_key=settings.openai_api_key,
            model=settings.llm_model,
            temperature=0.3
        )

    def analyze_logs(self, log_content: str) -> dict:
        """Analyze logs for security incidents."""
        basic_analysis = self._basic_log_analysis(log_content)
        llm_analysis = self._llm_log_analysis(log_content)

        return {
            "timestamp": datetime.now().isoformat(),
            "total_lines": len(log_content.split("\n")),
            "basic_analysis": basic_analysis,
            "llm_analysis": llm_analysis,
            "risk_score": self._calculate_risk_score(basic_analysis, llm_analysis),
            "incidents": self._extract_incidents(basic_analysis, llm_analysis)
        }

    def _basic_log_analysis(self, log_content: str) -> dict:
        """Perform basic log analysis."""
        lines = log_content.split("\n")

        error_count = sum(1 for line in lines if "error" in line.lower())
        warning_count = sum(1 for line in lines if "warning" in line.lower())
        failed_auth = sum(1 for line in lines if "failed" in line.lower() and "auth" in line.lower())
        access_denied = sum(1 for line in lines if "denied" in line.lower() or "forbidden" in line.lower())
        suspicious_ips = self._extract_suspicious_ips(log_content)

        return {
            "error_count": error_count,
            "warning_count": warning_count,
            "failed_authentication": failed_auth,
            "access_denied": access_denied,
            "suspicious_ips": suspicious_ips,
            "total_lines": len(lines)
        }

    def _llm_log_analysis(self, log_content: str) -> str:
        """Use LLM for deeper log analysis."""
        # Truncate if too long
        truncated_logs = log_content[:3000] if len(log_content) > 3000 else log_content

        prompt = f"""Analyze the following system logs for security incidents and anomalies:

Logs (first 3000 chars):
{truncated_logs}

Provide analysis in JSON format with fields: incidents_found (list), severity_level (low/medium/high/critical), and analysis_summary."""

        response = self.llm.invoke([HumanMessage(content=prompt)])
        return response.content

    def _calculate_risk_score(self, basic: dict, llm_analysis: str) -> int:
        """Calculate overall risk score (0-100)."""
        score = 0

        score += min(basic.get("error_count", 0) * 2, 20)
        score += min(basic.get("failed_authentication", 0) * 5, 25)
        score += min(basic.get("access_denied", 0) * 3, 20)
        score += min(len(basic.get("suspicious_ips", [])) * 10, 20)

        if "critical" in llm_analysis.lower():
            score += 15
        elif "high" in llm_analysis.lower():
            score += 10

        return min(score, 100)

    def _extract_incidents(self, basic: dict, llm_analysis: str) -> list[str]:
        """Extract security incidents from analysis."""
        incidents = []

        if basic.get("failed_authentication", 0) > 5:
            incidents.append(f"Multiple failed authentication attempts: {basic['failed_authentication']}")
        if basic.get("access_denied", 0) > 3:
            incidents.append(f"Multiple access denied events: {basic['access_denied']}")
        if basic.get("suspicious_ips"):
            incidents.append(f"Suspicious IP addresses detected: {', '.join(basic['suspicious_ips'])}")

        return incidents

    @staticmethod
    def _extract_suspicious_ips(log_content: str) -> list[str]:
        """Extract suspicious IP addresses from logs."""
        import re
        ip_pattern = r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b'
        ips = re.findall(ip_pattern, log_content)

        # Filter out common internal IPs
        suspicious = [
            ip for ip in set(ips)
            if not ip.startswith(("127.", "192.168.", "10.", "172."))
        ]
        return suspicious[:10]  # Return top 10
