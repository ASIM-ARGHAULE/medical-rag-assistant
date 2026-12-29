
from src.tools import search_medical_knowledge

result = search_medical_knowledge.invoke({
    "query": "What are the symptoms of diabetes?"
})

print("\n===== MEDICAL TOOL RESULT =====\n")

print(result)
