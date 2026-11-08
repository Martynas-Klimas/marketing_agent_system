import os
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process, LLM

# Load environment variables
load_dotenv()

# Initialize Local Qwen 2.5 7B LLM using CrewAI's native LLM class
local_llm = LLM(
    model="ollama/qwen2.5:7b",
    base_url="http://localhost:11434"
)

# ==========================================
# 1. DEFINE AGENTS
# ==========================================

copywriter = Agent(
    role="B2B IT Social Media Copywriter",
    goal="Sukurti įtraukiantį B2B įrašą LinkedIn tinklui apie AI automatizaciją.",
    backstory="Esi patyręs technologijų rinkodaros specialistas, puikiai išmanantis B2B auditorijos poreikius.",
    llm=local_llm,
    verbose=True
)

reviewer = Agent(
    role="Rinkodaros Vadovas ir Etikos Tikrintojas",
    goal="Peržiūrėti sugeneruotą tekstą ir užtikrinti, kad jis atitinka kokybės standartus bei turi AI skaidrumo žymą.",
    backstory="Esi griežtas redaktorius, siekiantis aukščiausios teksto kokybės ir taisyklingos lietuvių kalbos.",
    llm=local_llm,
    verbose=True
)

# ==========================================
# 2. DEFINE TASKS
# ==========================================

write_task = Task(
    description=(
        "Parašyk trumpą (iki 150 žodžių) LinkedIn įrašą apie įmonių procesų automatizavimą naudojant AI agentus. "
        "Įtrauk raginimą veikti (CTA) su raktažodžiu 'DEMO'."
    ),
    expected_output="Gatavas LinkedIn įrašo tekstas su heštedais (hashtags).",
    agent=copywriter
)

review_task = Task(
    description=(
        "Patikrink 'write_task' sugeneruotą tekstą. Pataisyk gramatiką (jei reikia) "
        "ir teksto pabaigoje pridėk žymą: '#AIGenerated'."
    ),
    expected_output="Galutinis, patvirtintas ir suredaguotas LinkedIn įrašo tekstas.",
    agent=reviewer
)

# ==========================================
# 3. ASSEMBLE CREW & RUN
# ==========================================

marketing_crew = Crew(
    agents=[copywriter, reviewer],
    tasks=[write_task, review_task],
    process=Process.sequential,
    verbose=True
)

if __name__ == "__main__":
    print("\n--- PALEIDŽIAMAS VIETINIS CREWAI SU QWEN 2.5:7B ---\n")
    result = marketing_crew.kickoff()
    print("\n================ GALUTINIS REZULTATAS ================\n")
    print(result)