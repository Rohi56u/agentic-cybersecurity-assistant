"""Multi-agent system for cybersecurity analysis using LangGraph."""

from typing import TypedDict, Annotated, Sequence
from langchain_openai import ChatOpenAI
from langchain.schema import BaseMessage, HumanMessage, AIMessage
from langchain_core.tools import tool
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolExecutor, ToolInvocation
import json
from rag_system import RAGSystem
from config import settings


class AgentState(TypedDict):
    """State shared across all agents in the workflow."""
    messages: Annotated[Sequence[BaseMessage], "Messages in the conversation"]
    task: str
    analysis_results: dict
    recommendations: list[str]
    current_agent: str


class CybersecurityAgents:
    """Multi-agent system for cybersecurity analysis."""

    def __init__(self, rag_system: RAGSystem):
        """Initialize the multi-agent system."""
        self.rag_system = rag_system
        self.llm = ChatOpenAI(
            api_key=settings.openai_api_key,
            model=settings.llm_model,
            temperature=0.3
        )
        self.graph = self._build_graph()

    @tool
    def retrieve_threat_intelligence(self, query: str) -> str:
        """Retrieve threat intelligence from the knowledge base."""
        docs = self.rag_system.retrieve(query, k=3)
        if not docs:
            return "No relevant threat intelligence found."
        return "\n".join([f"- {doc.page_content}" for doc in docs])

    @tool
    def analyze_threat_severity(self, threat_description: str) -> str:
        """Analyze the severity of a threat."""
        prompt = f"""Analyze the severity of the following threat and provide a risk score (1-10):
        
Threat: {threat_description}

Provide your analysis in JSON format with fields: severity_score, risk_level (low/medium/high/critical), and brief_explanation."""
        response = self.llm.invoke([HumanMessage(content=prompt)])
        return response.content

    @tool
    def generate_remediation_steps(self, threat_analysis: str) -> str:
        """Generate remediation steps for identified threats."""
        prompt = f"""Based on the following threat analysis, generate specific remediation steps:

Analysis: {threat_analysis}

Provide remediation steps in JSON format with fields: priority (high/medium/low), action, and estimated_time."""
        response = self.llm.invoke([HumanMessage(content=prompt)])
        return response.content

    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow."""
        workflow = StateGraph(AgentState)

        # Define agent nodes
        workflow.add_node("planner", self._planner_node)
        workflow.add_node("researcher", self._researcher_node)
        workflow.add_node("analyzer", self._analyzer_node)
        workflow.add_node("responder", self._responder_node)
        workflow.add_node("end", self._end_node)

        # Define edges
        workflow.set_entry_point("planner")
        workflow.add_edge("planner", "researcher")
        workflow.add_edge("researcher", "analyzer")
        workflow.add_edge("analyzer", "responder")
        workflow.add_edge("responder", "end")

        return workflow.compile()

    def _planner_node(self, state: AgentState) -> AgentState:
        """Planner agent: Decomposes the security task into subtasks."""
        prompt = f"""You are a security planning agent. Analyze the following security task and break it down into specific subtasks:

Task: {state['task']}

Provide your plan in JSON format with fields: subtasks (list), priority_order, and estimated_effort."""
        response = self.llm.invoke([HumanMessage(content=prompt)])
        state["messages"].append(AIMessage(content=response.content))
        state["current_agent"] = "planner"
        return state

    def _researcher_node(self, state: AgentState) -> AgentState:
        """Researcher agent: Gathers threat intelligence and context."""
        # Extract key terms from the task
        prompt = f"""Extract key security terms and threats from this task for research:
Task: {state['task']}

Provide a JSON list of search queries."""
        response = self.llm.invoke([HumanMessage(content=prompt)])

        # Retrieve threat intelligence
        try:
            queries = json.loads(response.content)
            if isinstance(queries, dict) and "queries" in queries:
                queries = queries["queries"]
            elif not isinstance(queries, list):
                queries = [state['task']]
        except:
            queries = [state['task']]

        intelligence = []
        for query in queries[:3]:  # Limit to 3 queries
            result = self.retrieve_threat_intelligence(query)
            intelligence.append(result)

        research_summary = f"Threat Intelligence Retrieved:\n" + "\n".join(intelligence)
        state["messages"].append(AIMessage(content=research_summary))
        state["current_agent"] = "researcher"
        return state

    def _analyzer_node(self, state: AgentState) -> AgentState:
        """Analyzer agent: Performs detailed security analysis."""
        # Combine all previous context
        context = "\n".join([msg.content for msg in state["messages"][-3:]])

        prompt = f"""You are a security analyst. Based on the following context, perform a detailed security analysis:

Context: {context}

Provide analysis in JSON format with fields: threats_identified (list), risk_assessment, affected_components, and impact_analysis."""
        response = self.llm.invoke([HumanMessage(content=prompt)])

        try:
            analysis = json.loads(response.content)
            state["analysis_results"] = analysis
        except:
            state["analysis_results"] = {"raw_analysis": response.content}

        state["messages"].append(AIMessage(content=response.content))
        state["current_agent"] = "analyzer"
        return state

    def _responder_node(self, state: AgentState) -> AgentState:
        """Responder agent: Generates incident response recommendations."""
        analysis_context = json.dumps(state.get("analysis_results", {}), indent=2)

        prompt = f"""You are an incident response specialist. Based on the security analysis below, generate actionable response recommendations:

Analysis: {analysis_context}

Provide recommendations in JSON format with fields: immediate_actions (list), short_term_actions (list), long_term_actions (list), and priority_matrix."""
        response = self.llm.invoke([HumanMessage(content=prompt)])

        try:
            recommendations = json.loads(response.content)
            state["recommendations"] = [
                recommendations.get("immediate_actions", []),
                recommendations.get("short_term_actions", []),
                recommendations.get("long_term_actions", [])
            ]
        except:
            state["recommendations"] = [response.content]

        state["messages"].append(AIMessage(content=response.content))
        state["current_agent"] = "responder"
        return state

    def _end_node(self, state: AgentState) -> AgentState:
        """End node: Finalizes the analysis."""
        state["current_agent"] = "end"
        return state

    def run_analysis(self, task: str) -> dict:
        """Run the complete analysis workflow."""
        initial_state: AgentState = {
            "messages": [HumanMessage(content=task)],
            "task": task,
            "analysis_results": {},
            "recommendations": [],
            "current_agent": "start"
        }

        result = self.graph.invoke(initial_state)
        return {
            "task": task,
            "analysis_results": result.get("analysis_results", {}),
            "recommendations": result.get("recommendations", []),
            "messages": [msg.content for msg in result.get("messages", [])]
        }
