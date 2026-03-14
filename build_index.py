from utils import CompanyBot

print("🚀 Initializing Telematic AI Knowledge Builder...")

bot =CompanyBot()

print("📡 Loading Company Documents...")

result = bot.load_company_knowledge(
    folder="company_documents"
)

print(result)

print("✅ Vector Database Ready")