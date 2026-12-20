
# goal:- Transcription ki summary generate karna hai.

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.runnables import RunnablePassthrough,RunnableLambda

import os
from dotenv import load_dotenv
load_dotenv()

# making get_llm function
def get_llm():
    return ChatGroq(model = "qwen/qwen3.8-27b",temperature=0.2,groq_api_key=os.getenv("qwen/qwen3.8-27b"),max_tokens=None)

# making a splitter function
def split_transcript(transcript: str)->list:
    splitter=RecursiveCharacterTextSplitter(
        chunk_size=3000,
        chunk_overlap=200
    )

# transcript that is just given by wisper.
    return splitter.split_text(transcript) # means transcript ke chunk mil jayenge in list format.

# making a final summarizer function.
def summarize(transcript : str) -> str:
    llm = get_llm()

    map_prompt = ChatPromptTemplate.from_messages(
        [
        ("system", "Summarize this portion of a meeting transcript concisely."),
        ("human", "{text}"),
    ]
    )

    map_chain = map_prompt | llm | StrOutputParser()

    chunks = split_transcript(transcript) # chunks in list format.

    chunk_summaries = [map_chain.invoke({"text" : chunk}) for chunk in chunks]  # all summaries of chunks in list format.

    partial_summaries = "\n\n".join(chunk_summaries) # joining all the summaries-> this creates the issue that some summaries are repeated due to chunk_overlap

    combined_prompt = ChatPromptTemplate.from_messages( # thats why we are using combined prompt.
        [
        (
            "system",
            "You are an expert meeting summarizer. Combine these partial summaries "
            "into one final professional meeting summary in bullet points.",
        ),
        ("human", "{text}"),
    ]
    )

    # combined_chain = (
    #     RunnablePassthrough() | RunnableLambda(lambda x:{"text":x}) | combined_prompt | llm | StrOutputParser()
    # )    
    
    # return combined_chain.invoke(partial_summaries)

    combined_chain= combined_prompt | llm | StrOutputParser()

    return combined_chain.invoke({"text":partial_summaries})

# means both types of writing are same i.e we have to send text in form of dict.
# RunnableLambda convets the string into dict.

# make a function for title.
def generate_title(transcipt : str) -> str:
    llm = get_llm()

    

    title_chain = (
        RunnablePassthrough() | RunnableLambda(lambda x:{"text":x}) | 
        ChatPromptTemplate.from_messages([
             (
                "system",
                "Based on the meeting transcript, generate a short professional meeting title "
                "(max 8 words). Only return the title, nothing else.",
            ),
            ("human", "{text}"),
        ])
        | llm
        |StrOutputParser()
    )

    return title_chain.invoke(transcipt[:2000])








    