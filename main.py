import pandas as pd
import nltk
from preprocessing import preprocess
from summarizer import summarize

nltk.download('punkt')
nltk.download('punkt_tab')

data = pd.read_csv("dataset/medical_transcriptions.csv")

report = data['transcription'].sample(1).values[0]

print("Original Report:\n")
print(report)

print("\nSummary:\n")
print(summarize(report))