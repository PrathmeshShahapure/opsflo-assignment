from dotenv import load_dotenv
from langchain_groq import ChatGroq
from typing import Literal
from pydantic import BaseModel
from database import initialize_db, save_complaint

class ComplaintResult(BaseModel):
    category: Literal["Electrical", "Mechanical", "Sensor", "Unknown"]
    priority: Literal["Low", "Medium", "High"]

DANGER_WORDS = ["smoke", "fire", "spark", "burning", "electric shock"]


SYSTEM_PROMPT = """ 
You classify maintenance complaints for industrial equipment.

Category:
- Electrical: wiring, power, voltage, current
- Mechanical: bearings, vibration, noise, alignment, lubrication
- Sensor: wrong or unstable readings, calibration
- Unknown: unclear or not a maintenance problem

Priority:
- High: safety hazard or equipment stopped
- Medium: working poorly, needs attention soon
- Low: minor issue, or not a maintenance problem
"""

load_dotenv()
llm = ChatGroq(model="qwen/qwen3.8-27b", temperature=0, reasoning_effort="none")
classifier = llm.with_structured_output(ComplaintResult)


def process_complaint(complaint):

    result = classifier.invoke([ ("system", SYSTEM_PROMPT),("human", complaint),])
    data = result.model_dump()

    text = complaint.lower()
    if any(word in text for word in DANGER_WORDS):
        data["priority"] = "High"

    new_id = save_complaint(complaint, data["category"], data["priority"])

    return {"id": new_id, "complaint": complaint, **data}


if __name__ == "__main__":
    initialize_db()
    print(process_complaint(input("Complaint: ")))
