from typing import TypedDict
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.sqlite import SqliteSaver
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from dotenv import load_dotenv
import sqlite3

load_dotenv()


class ConversationState(TypedDict):
    topic: str
    history:str
    response: str

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
db_path = "research_memory.db"
conn = sqlite3.connect(db_path, check_same_thread=False)
checkpointer = SqliteSaver(conn)

def research(state:ConversationState):
    try:
        print(f"\n Researching topic: {state['topic']}")
        history_context = f"\n\n Previous research history: \n{state['history']}" if state['history'] else ""
        response = llm.invoke([
            SystemMessage(content="""You are an experienced research analyst. 
                          You build on previous research, if available, and go deeper with each iteration.
                          Provide concise summaries and insights on the research topic."""),
            
            HumanMessage(content=f"""Research this topic: {state['topic']}{history_context}

                If previous research exists:
                - Identify what was NOT covered before and focus there
                - Challenge any assumptions made in previous research  
                - Introduce new angles or perspectives not yet explored
                - Do NOT repeat what was already covered

                If this is the first run, provide a solid foundation.""")          
            ])
        return {"response": response.content}
    except Exception as e:
        print(f"Error during research: {e}")
        return {"response": "Error occured during research."}
    

def update_history(state:ConversationState):
    try:
        print(f"\n Updating history for topic: {state['topic']}")
        updated_history = state['history'] + f"\n\n --- Session ---\n{state['response']}" if state['history'] else state['response']
        return {"history": updated_history}
    except Exception as e:
        print(f"Error during history update: {e}")
        return {"history": state['history']}
    
def build_pipeline():
    workflow = StateGraph(ConversationState)
    workflow.add_node("research", research)
    workflow.add_node("update_history", update_history)
    
    workflow.set_entry_point("research")
    workflow.add_edge("research", "update_history")
    workflow.add_edge("update_history",END)
    return workflow.compile(checkpointer=checkpointer)

pipeline = build_pipeline()

def run_pipeline(topic:str):
    thread_id = topic.lower().replace(" ", "_")
    print(f"\n🧵 Session ID: {thread_id} | Database: {db_path}")

    config = {"configurable":{"thread_id": thread_id}}

    existing_state = pipeline.get_state(config)
    if existing_state and existing_state.values:
        print(f"\n🔄 Found previous research for the topic, building on it...")
        current_history = existing_state.values.get("history", "")
    else:
        print(f"\n🚀 Starting fresh research on the topic...")
        current_history = ""

    result = pipeline.invoke(
        {"topic": topic, "history": current_history, "response": ""},
        config=config
    )
    # print(f"\nFinal Research Output for '{topic}':\n{result['response']}")
    return result, current_history

if __name__ == "__main__":
    topic = input("\nEnter a research topic: ")
    result, previous_history = run_pipeline(topic)
  
    if previous_history:
        print("\n" + "="*50)
        print("PREVIOUS RESEARCH")
        print("="*50)
        print(previous_history)
    else:
        print("\n🆕 First run — no previous research to compare")

    print("\n" + "="*50)
    print("NEW RESEARCH THIS RUN")
    print("="*50)
    print(result["response"])