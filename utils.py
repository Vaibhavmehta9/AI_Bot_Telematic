# =====================================================
# 🚀 TELECOM GENAI COPILOT - FINAL STABLE VERSION
# =====================================================

import os
import io
import gc
import cv2
import platform
import numpy as np
import pandas as pd
import pytesseract
import pdfplumber

from PIL import Image, ImageDraw
from dotenv import load_dotenv
from pptx import Presentation
from docx import Document as DocxDocument

from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_groq import ChatGroq

load_dotenv()

# =====================================================
# ✅ TESSERACT CONFIG
# =====================================================
if platform.system() == "Windows":
    pytesseract.pytesseract.tesseract_cmd = \
        r"C:\Program Files\Tesseract-OCR\tesseract.exe"
else:
    pytesseract.pytesseract.tesseract_cmd = "/usr/bin/tesseract"

VECTOR_PATH = "./vector_db"

IMPORTANT_KEYWORDS = [
    "alarm","lte","5g","rf","bts",
    "antenna","failure","throughput","GSM"
    "handover","packet loss","kpi","scenario","faultid","down","Site","sector","OSS","Node","gNodeB","eNodeB","RAN","core","transport","latency","interference"
]

SYSTEM_PROMPT = """
You are Senior Telecom RAN Engineer.

1. Issue Identification
2. Root Cause
3. Parameter Check
4. Corrective Action
5. Verification
6. Hardware Failure Probability %

CONTEXT:
{context}
"""

# =====================================================
def safe_gray(img):

    if img is None:
        return None

    if len(img.shape) == 2:
        return img

    if img.shape[2] == 4:
        img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)

    return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)


# =====================================================
class CompanyBot:

    def __init__(self):

        print("🚀 Telecom AI Copilot Starting")

        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )

        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=800,
            chunk_overlap=120
        )

        # ✅ LOAD EXISTING VECTOR DB
        self.vector_db = Chroma(
            persist_directory=VECTOR_PATH,
            embedding_function=self.embeddings
        )

        self.retriever = self.vector_db.as_retriever(
            search_kwargs={"k":3}
        )

        # ✅ GROQ LLM
        self.llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=0
        )

    # =================================================
    def call_llm(self, prompt):
        return self.llm.invoke(prompt).content

    # =================================================
    def is_important(self, text):

        if not text:
            return False

        t = text.lower()
        return any(k in t for k in IMPORTANT_KEYWORDS)

    # =================================================
    def process_pdf(self, file):

        text = ""
        with pdfplumber.open(file) as pdf:
            for page in pdf.pages:
                t = page.extract_text()
                if t:
                    text += t
        return text

    # =================================================
    def process_docx(self, file):

        doc = DocxDocument(file)
        return "\n".join(p.text for p in doc.paragraphs)

    # =================================================
    def process_excel(self, file):

        docs=[]
        xls=pd.ExcelFile(file)

        for s in xls.sheet_names:
            df=pd.read_excel(xls,s)
            txt=df.to_string()

            if self.is_important(txt):
                docs.append(Document(page_content=txt[:1000]))

        return docs

    # =================================================
    def process_image(self, blob):

        try:
            img = Image.open(io.BytesIO(blob)).convert("RGB")
            gray = safe_gray(np.array(img))

            return pytesseract.image_to_string(
                gray,
                config="--oem 3 --psm 6"
            )
        except:
            return ""

    # =================================================
    def process_ppt(self, file):

        prs = Presentation(file)
        docs=[]

        for slide in prs.slides:

            slide_text=[]

            for shape in slide.shapes:

                if shape.has_text_frame:
                    for p in shape.text_frame.paragraphs:
                        slide_text.append(p.text)

                if shape.shape_type==13:
                    try:
                        img = Image.open(
                            io.BytesIO(shape.image.blob)
                        )

                        if img.format=="WMF":
                            continue

                        slide_text.append(
                            self.process_image(
                                shape.image.blob
                            )
                        )
                    except:
                        pass

            final="\n".join(slide_text)

            if self.is_important(final):
                docs.append(
                    Document(page_content=final[:1000])
                )

        return docs

    # =================================================
    def generate_network_image(self, issue):

        img=Image.new("RGB",(900,500),"white")
        draw=ImageDraw.Draw(img)

        blocks=["UE","Antenna","gNodeB","Transport","Core"]

        x=40
        for b in blocks:
            draw.rectangle((x,200,x+150,260),
                           outline="black",width=2)
            draw.text((x+30,220),b,fill="black")
            x+=170

        path="solution.png"
        img.save(path)

        return path

    # =================================================
    # ✅ FINAL FIXED ANSWER FUNCTION
    # =================================================
    def get_answer(self, query, module=None, language=None):

        docs = self.retriever.invoke(query)

        context="\n".join(
            d.page_content[:600] for d in docs
        )

        prompt = ChatPromptTemplate.from_template(
            SYSTEM_PROMPT
        )

        final_prompt = prompt.format(context=context)

        answer = self.call_llm(
f"""
{final_prompt}

Engineer Query: {query}
Module: {module}
Language: {language}
"""
        )

        image=self.generate_network_image(query)

        return {
            "answer": answer,
           
        }