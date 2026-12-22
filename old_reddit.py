import logging
import os
import pathlib
import time
import yaml
import re
import string
import datetime as dt
import pandas as pd
import numpy as np
import praw
import spacy
import matplotlib.pyplot as plt
import seaborn as sns
from google.cloud import bigquery
from bertopic import BERTopic
from sentence_transformers import SentenceTransformer
from sklearn.feature_extraction.text import CountVectorizer
from hdbscan import HDBSCAN

# Logging setup
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger()

def timing_decorator(func):
    """Decorator to measure execution time of functions."""
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        elapsed_time = end_time - start_time
        logger.info(f"Function {func.__name__} took {elapsed_time:.1f} seconds to execute.")
        return result
    return wrapper

def get_config():
    """Load configuration from YAML file."""
    root_path = pathlib.Path(__file__).parent.parent.resolve()
    with open(f"{root_path}/config/config.yml", "rt") as config_yaml:
        return yaml.safe_load(config_yaml.read().rstrip())

def clean_text(text):
    """Cleans text by removing URLs, mentions, punctuation, and extra spaces."""
    text = re.sub(r'https://\S*', '', text)
    text = re.sub(r'@\S*', '', text)
    text = re.sub(r'|'.join((r'\r', r'\n')), '', text)
    text = re.sub(r'([!()\-{};:,<>./?@#$%^&*_~]){2,}', lambda x: x.group()[0], text)
    text = text.lower()
    text = text.translate(str.maketrans('', '', string.punctuation))
    text = re.sub(r'[^a-z0-9\s-]', '', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text if sum([i.isalpha() for i in text]) > 0 and len(text.split()) >= 5 else ''

def pull_subreddit_text(reddit, subreddit_name, post_limit=100, days_limit=None):
    """Pulls text from subreddit posts and comments."""
    subreddit = reddit.subreddit(subreddit_name)
    documents = []
    time_limit = dt.datetime.now() - dt.timedelta(days=days_limit) if days_limit else None
    for post in subreddit.hot(limit=post_limit):
        if time_limit and dt.datetime.fromtimestamp(post.created_utc) < time_limit:
            continue
        post_observation = clean_text(f"{post.title} {post.selftext} {subreddit_name}")
        if post_observation:
            documents.append(post_observation)
        post.comments.replace_more(limit=0)
        for comment in post.comments:
            if isinstance(comment, praw.models.Comment):
                comment_observation = clean_text(comment.body)
                if comment_observation:
                    documents.append(f"{comment_observation} {post.title} {subreddit_name}")
    return pd.DataFrame({'text': documents, 'subreddit': subreddit_name})

# Reddit API connection
reddit = praw.Reddit(client_id=os.environ["REDDIT_CLIENT_ID"], client_secret=os.environ["REDDIT_CLIENT_SECRET"], user_agent="VDuke_Topics")

# Extract data from subreddits
subreddit_names = ["DestinyTheGame", "Destiny2", "LowSodiumDestiny"]
df = pd.concat([pull_subreddit_text(reddit, name, post_limit=200) for name in subreddit_names])
df = df.drop_duplicates()
df['text_length'] = df['text'].apply(lambda x: len(x.split()))
df = df[(df['text_length'] < 2000) & (df['text_length'] > 5)]

# Load Sentence Transformer model
sentence_model = SentenceTransformer("all-MiniLM-L6-v2")
embedding = sentence_model.encode(df['text'].tolist())

# Load spacy stopwords
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    from spacy.cli import download
    download("en_core_web_sm")
    nlp = spacy.load("en_core_web_sm")
stop_words = list(nlp.Defaults.stop_words)

# BERTopic Model Setup
vectorizer_model = CountVectorizer(ngram_range=(1, 2), stop_words=stop_words)
cluster_model = HDBSCAN(min_cluster_size=100, min_samples=10, metric='euclidean', prediction_data=True)
topic_model = BERTopic(embedding_model=sentence_model, language='English', verbose=True, calculate_probabilities=True, vectorizer_model=vectorizer_model, min_topic_size=50, hdbscan_model=cluster_model)

# Fit model and reduce outliers
topics, probs = topic_model.fit_transform(df['text'].tolist(), embedding)
topic_model.topics_ = topic_model.reduce_outliers(df['text'].tolist(), topics, probs, strategy="probabilities")
topic_model.save("bertopic_model_reduced_outliers")

# Get topic labels
topic_labels = [(topic_id, ' '.join([word for word, _ in topic_model.get_topic(topic_id)[:10]])) for topic_id in range(len(topic_model.get_topic_info())) if topic_model.get_topic(topic_id)]
topic_labels_df = pd.DataFrame(topic_labels, columns=["Topic_ID", "Topic_Name"])

# Merge topics with DataFrame
df['Topic'] = topic_model.topics_
df['Prob'] = probs.max(axis=1)
df = df.merge(topic_labels_df, left_on="Topic", right_on="Topic_ID").sort_values(by=["Topic", "Prob"], ascending=[True, False]).reset_index(drop=True)

# Plot topic distributions
for subreddit in df['subreddit'].unique():
    plt.figure(figsize=(10, 6))
    sns.barplot(data=df[df['subreddit'] == subreddit].groupby('Topic_Name').size().reset_index(name='Counts'), x='Counts', y='Topic_Name', palette='viridis')
    plt.title(f'Topic Distribution for Subreddit: {subreddit}')
    plt.xlabel('Count')
    plt.ylabel('Topic Name')
    plt.show()