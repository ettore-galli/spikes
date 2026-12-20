from typing import Any, Callable

from pydantic_ai import Agent

from pydantic_ai_spikes.ai_extract_info.telemetry import setup_telemetry
from pydantic_ai_spikes.ai_extract_info.agent import AgentDeps, create_json_agent, create_text_agent

PROMPT = ">> "


def cli_loop(agent: Agent, console_response: Callable[..., Any]):
    while True:
        user_input = str(input(PROMPT))
        response = agent.run_sync(user_input, deps=AgentDeps())
        console_response("\n", "-" * 78, "\n", response.output, "\n", "-" * 78, "\n")


def one_shot(agent: Agent, user_input: str, console_response: Callable[..., Any]):
    response = agent.run_sync(user_input, deps=AgentDeps())
    console_response("\n", "-" * 78, "\n", response.output, "\n", "-" * 78, "\n")


if __name__ == "__main__":
    setup_telemetry()
 

    example0 = """
        Key: F major
        Time: 4/4
        Style: pop-rock ballad
        Bars:
        L: 1/8
        1: C5(1) B4(1) A4(1) G4(1) A4(4)-        
        2: A4(1) G4(2) F4(1)- F4(4)
        3: C5(1) B4(1) A4(1) G4(1) A4(4)-    
        4: A4(1) C5(2) B4(4)- B4(4)
        5: C5(1) B4(1) A4(1) G4(1) A4(4)-        
        6: A4(1) G4(2) F4(1)- F4(4)
        7: C5(1) B4(1) A4(1) G4(1) A4(4)-    
        8: A4(1) A4(2) G#4(4)- G^4(4)
    """

    example1 = """
        Key: F major
        Time: 4/4
        Style: pop-rock ballad
        Bars:
        L: 1/8
        1: C5(1) B4(1) A4(1) G4(1) A4(4)-        
        2: A4(1) G4(2) F4(1)- F4(4)
        3: C5(1) B4(1) A4(1) G4(1) A4(4)-    
        4: A4(1) C5(2) B4(4)- B4(4)
        5: C5(1) B4(1) A4(1) G4(1) A4(4)-        
        6: A4(1) G4(2) F4(1)- F4(4)
        7: C5(1) B4(1) A4(1) G4(1) A4(4)-    
        8: A4(1) A4(2) G#4(4)- G^4(4)
    """

    example2 = """
        Key: F major
        Time: 4/4
        Style: pop-rock ballad
        Bars:
        L: 1/8
        1: C5(1) B4(1) A4(1) G4(1) A4(4)-        
        2: A4(1) G4(2) F4(1)- F4(4)
        3: C5(1) B4(1) A4(1) G4(1) A4(4)-    
        4: A4(1) A4(2) G#4(4)- G^4(4)
    """
    # cli_loop(agent=create_agent(), console_response=print)
    one_shot(agent=create_text_agent(), user_input=example0, console_response=print)
