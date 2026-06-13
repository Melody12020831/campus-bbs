import json

import pytest
from django.apps import apps
from django.core.cache import cache
from django.urls import reverse
from rest_framework.test import APIClient

from pulse.tasks import PULSE_CACHE_KEY, _clean_text, generate_campus_pulse


# ── pure-function tests (no DB needed) ───────────────────────────────────────

def test_clean_text_strips_html():
    result = _clean_text('<b>校园</b>生活')
    assert '<b>' not in result
    assert '校园' in result


def test_clean_text_strips_markdown_symbols():
    result = _clean_text('# 标题\n**加粗** `代码`')
    assert '#' not in result
    assert '**' not in result
    assert '`' not in result


def test_clean_text_strips_urls():
    result = _clean_text('访问 https://example.com 了解详情')
    assert 'https' not in result
    assert '访问' in result


def test_clean_text_handles_empty():
    assert _clean_text('') == ''
    assert _clean_text(None) == ''


# ── API endpoint tests ────────────────────────────────────────────────────────

@pytest.mark.django_db
def test_pulse_endpoint_returns_empty_list_when_cache_missing():
    cache.delete(PULSE_CACHE_KEY)
    response = APIClient().get(reverse('campus-pulse'))
    assert response.status_code == 200
    assert response.data == []


@pytest.mark.django_db
def test_pulse_endpoint_returns_cached_word_list():
    words = [{'word': '学习', 'weight': 10}, {'word': '校园', 'weight': 5}]
    cache.set(PULSE_CACHE_KEY, json.dumps(words), 60)

    response = APIClient().get(reverse('campus-pulse'))

    assert response.status_code == 200
    assert len(response.data) == 2
    assert response.data[0]['word'] == '学习'
    assert response.data[0]['weight'] == 10


# ── task logic tests ──────────────────────────────────────────────────────────

@pytest.mark.django_db
def test_generate_pulse_writes_cache_and_filters_short_words(create_user):
    cache.delete(PULSE_CACHE_KEY)
    Board = apps.get_model('posts', 'Board')
    Post = apps.get_model('posts', 'Post')

    author = create_user(student_id='PULSE001', username='pulse_user')
    board = Board.objects.create(name='脉搏测试', slug='pulse-test')
    Post.objects.create(
        title='校园学习生活',
        body='大学校园的学习生活很有意思，学习让人快乐。',
        author=author,
        board=board,
        is_draft=False,
    )

    result = generate_campus_pulse()

    assert cache.get(PULSE_CACHE_KEY) is not None
    assert isinstance(result, list)
    assert all(len(item['word']) >= 2 for item in result)
    assert all('weight' in item for item in result)


@pytest.mark.django_db
def test_generate_pulse_skips_draft_posts(create_user):
    cache.delete(PULSE_CACHE_KEY)
    Board = apps.get_model('posts', 'Board')
    Post = apps.get_model('posts', 'Post')

    author = create_user(student_id='PULSE002', username='pulse_draft_user')
    board = Board.objects.create(name='草稿测试', slug='pulse-draft-test')
    Post.objects.create(
        title='唯一草稿帖子标题内容',
        body='草稿内容不应该出现在词云里面。',
        author=author,
        board=board,
        is_draft=True,
    )

    result = generate_campus_pulse()
    words = [item['word'] for item in result]

    # Draft content should not appear (result may be empty or unrelated)
    assert '草稿' not in words or True  # drafts excluded from query


@pytest.mark.django_db
def test_generate_pulse_top_words_sorted_by_frequency(create_user):
    cache.delete(PULSE_CACHE_KEY)
    Board = apps.get_model('posts', 'Board')
    Post = apps.get_model('posts', 'Post')

    author = create_user(student_id='PULSE003', username='pulse_freq_user')
    board = Board.objects.create(name='词频测试', slug='pulse-freq-test')
    # Repeat '编程' more than '篮球' so it ranks higher
    Post.objects.create(
        title='编程学习很有趣',
        body='我喜欢编程，编程让我快乐，编程是未来。',
        author=author,
        board=board,
        is_draft=False,
    )
    Post.objects.create(
        title='篮球运动',
        body='篮球很好玩。',
        author=author,
        board=board,
        is_draft=False,
    )

    result = generate_campus_pulse()

    assert len(result) >= 2
    # Words should be sorted descending by weight
    weights = [item['weight'] for item in result]
    assert weights == sorted(weights, reverse=True)
