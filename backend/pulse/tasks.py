import json
import re
from collections import Counter
from datetime import timedelta

import jieba
from celery import shared_task
from django.core.cache import cache
from django.utils import timezone

PULSE_CACHE_KEY = 'pulse:daily_words'
PULSE_CACHE_TTL = 30 * 60  # 30 minutes

_stopwords_cache = None


def _load_stopwords():
    global _stopwords_cache
    if _stopwords_cache is None:
        import os
        path = os.path.join(os.path.dirname(__file__), 'stopwords.txt')
        try:
            with open(path, encoding='utf-8') as f:
                _stopwords_cache = {line.strip() for line in f if line.strip()}
        except FileNotFoundError:
            _stopwords_cache = set()
    return _stopwords_cache


def _clean_text(text):
    if not text:
        return ''
    text = re.sub(r'https?://\S+', '', text)
    text = re.sub(r'<[^>]+>', '', text)
    text = re.sub(r'[#*`_~\[\]()\-!>|@^$%&={}/\\]', ' ', text)
    return text.strip()


def generate_campus_pulse():
    from django.apps import apps
    Post = apps.get_model('posts', 'Post')
    Comment = apps.get_model('posts', 'Comment')

    since = timezone.now() - timedelta(hours=24)
    stopwords = _load_stopwords()

    texts = []
    for row in Post.objects.filter(created_at__gte=since, is_draft=False).values('title', 'body'):
        texts.append(_clean_text(row['title']))
        texts.append(_clean_text(row['body']))
    for row in Comment.objects.filter(created_at__gte=since).values('body'):
        texts.append(_clean_text(row['body']))

    counter = Counter()
    for text in texts:
        for word in jieba.cut(text, cut_all=False):
            word = word.strip()
            if len(word) >= 2 and word not in stopwords:
                counter[word] += 1

    top_words = [{'word': w, 'weight': c} for w, c in counter.most_common(50)]
    cache.set(PULSE_CACHE_KEY, json.dumps(top_words), PULSE_CACHE_TTL)
    return top_words


@shared_task(name='pulse.tasks.generate_campus_pulse_task')
def generate_campus_pulse_task():
    return generate_campus_pulse()
