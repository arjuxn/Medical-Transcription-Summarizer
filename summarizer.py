from sumy.summarizers.text_rank import TextRankSummarizer
from sumy.nlp.tokenizers import Tokenizer
from sumy.parsers.plaintext import PlaintextParser


def summarize(text):

    parser = PlaintextParser.from_string(text, Tokenizer("english"))

    summarizer = TextRankSummarizer()

    summary = summarizer(parser.document, 3)

    result = ""

    for sentence in summary:
        result += str(sentence)

    return result