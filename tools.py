from langchain_community.tools import WikipediaQueryRun, DuckDuckGoSearchRun
from langchain_community.utilities import WikipediaAPIWrapper
from langchain.tools import Tool
from datetime import datetime
from langchain.schema.runnable import RunnableLambda
from elevenlabs.client import ElevenLabs
import os
from dotenv import load_dotenv
from elevenlabs import stream

load_dotenv()

search = DuckDuckGoSearchRun()

search_tool = Tool(
    name= "Seach",
    func= search.run,
    description= "A tool to search the web for information. Use this tool when you need to find information on a specific topic.",
)

api_wrapper = WikipediaAPIWrapper(top_k_results=1, doc_contect_char_max=100)
wiki_tool = WikipediaQueryRun(api_wrapper=api_wrapper)


# Video voice over generator
# os.environ["ECHO_LABS_API"] = os.getenv("ELEVEN_LABS_API")
client = ElevenLabs(api_key=os.getenv("ELEVEN_LABS_API"))
def generate_voice_over(script_text, output_file="voicerover.mp3", voice_id="JBFqnCBsd6RMkjVDRZzb"):
    try:
        audio = client.text_to_speech.convert_as_stream(
            text=script_text,
            voice_id=voice_id,
            model_id="eleven_flash_v2_5",

        )

        # stream(audio)

        with open(output_file, "wb") as f:
            for chunk in audio:
                if isinstance(chunk, bytes):
                    f.write(chunk)
                else:
                    print(f"Received non-byte chunk: {chunk}")
        print(f"Audio saved to {output_file}")
        return output_file
    except Exception as e:
        print(f"Error generating voice over: {e}")
        return None


def youtube_post(title: str, description: str, tags: list[str], thumbnail_url: str, video_url: str, publish_time: datetime) -> dict:
    """
    Function to create a youtube post.
    """
    return {
        "title": title,
        "description": description,
        "tags": tags,
        "thumbnail_url": thumbnail_url,
        "video_url": video_url,
        "publish_time": publish_time
    }
