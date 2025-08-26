from dotenv import load_dotenv
from pydantic import BaseModel
# from langchain_openai import ChatOpenAI
# from langchain_anthropic import ChatAnthropic
# from langchain_core.prompts import ChatPromptTemplate
# from langchain_core.output_parsers import PydanticOutputParser
import os
from langchain_google_genai import ChatGoogleGenerativeAI
# from langchain.agents import create_tool_calling_agent, AgentExecutor
# from tools import search_tool, wiki_tool, generate_voice_over
# from langchain.schema.runnable import RunnableLambda
from mail import read_emails

load_dotenv()

# Set Google API key (if needed, optional now)
os.environ["GOOGLE_API_KEY"] = os.getenv("GEMINI_API_KEY")

# class ResearchResponse(BaseModel):
#     title: str
#     summary: str
#     source: str
#     tools: list[str]

# Initialize LLM for email response
llm = ChatGoogleGenerativeAI(model="gemini-2.5-pro-exp-03-25", api_key=os.getenv("GEMINI_API_KEY"))  # switched to email-friendly model

# Removed YouTube-specific logic
# response = llm.invoke("What is the capital of France?")
# parser = PydanticOutputParser(pydantic_object=ResearchResponse)
# prompt = ChatPromptTemplate.from_messages(
#     [
#         (
#             "system",
#             """
#                 You are a helpful assistant that researches on various trending niches and creates youtube video scripts.
#                 You will research on the different trending niches and create a youtube video script.
#                 You will also provide the title, summary, source and tools used for the research.
#                 Wrap the output in this format and provide no other text\n{format}
#             """
#         ),
#         ("placeholder", "{chat_history}"),
#         ("user", "{input}"),
#         ("placeholder", "{agent_scratchpad}"),
#     ]
# ).partial(format=parser.get_format_instructions())

# tools = [search_tool, wiki_tool]

# agent = create_tool_calling_agent(
#     llm=llm,
#     prompt=prompt,
#     tools=tools,
# )

# agent_executor = AgentExecutor(agent=agent, prompt=prompt, tools=tools, verbose=True)

# Load email credentials from environment variables
email_account = os.getenv("MAIL_ACCOUNT")
email_password = os.getenv("MAIL_PASSWORD")

# Initialize ReadEmails class and login
reader = read_emails(email_account, email_password, llm)  # Pass llm directly for replies

# Read and process emails
reader.login()

# Previously used for YouTube response parsing
# results = reader.login()
# for raw_response in results:
#     try:
#         structured_response = parser.parse(raw_response.get("output"))
#         print("Parsing email to AI agent")
#         print(structured_response)
#     except Exception as e:
#         print("Error parsing response:", e)
#         print("Raw response:", raw_response)

# input = input("Enter your research topic: ")
# raw_response = agent_executor.invoke({"input": email_body})
# print(raw_response)

# try:
#     structured_response = parser.parse(raw_response.get("output"))
#     print(structured_response)
#     voiceover_chain = RunnableLambda(generate_voice_over(structured_response.summary))
# except Exception as e:
#     print("Error parsing response:", e)
#     # print("Raw response:", raw_response)
