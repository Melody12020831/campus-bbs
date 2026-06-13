import pytest
from django.apps import apps
from django.urls import reverse
from rest_framework.test import APIClient

from pulse.utils import _clean_text, generate_campus_pulse

# ── pure-function tests ───────────────────────────────────────────────────────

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
def test_pulse_endpoint_returns_empty_list_with_no_posts():
    response = APIClient().get(reverse('campus-pulse'))
    assert response.status_code == 200
    assert response.data == []


@pytest.mark.django_db
def test_pulse_endpoint_returns_words_from_recent_posts(create_user):
    Board = apps.get_model('posts', 'Board')
    Post = apps.get_model('posts', 'Post')
    author = create_user(student_id='PULSE001', username='pulse_user')
    board = Board.objects.create(name='脉搏测试', slug='pulse-test')
    Post.objects.create(
        title='校园学习生活',
        body='大学校园的学习生活很有意思。',
        author=author, board=board, is_draft=False,
    )
    response = APIClient().get(reverse('campus-pulse'))
    assert response.status_code == 200
    assert len(response.data) > 0
    assert all(len(item['word']) >= 2 for item in response.data)


# ── generation logic tests ────────────────────────────────────────────────────

@pytest.mark.django_db
def test_generate_pulse_filters_short_words(create_user):
    Board = apps.get_model('posts', 'Board')
    Post = apps.get_model('posts', 'Post')
    author = create_user(student_id='PULSE002', username='pulse_user2')
    board = Board.objects.create(name='词长测试', slug='pulse-len-test')
    Post.objects.create(
        title='校园学习生活',
        body='大学校园的学习生活很有意思，学习让人快乐。',
        author=author, board=board, is_draft=False,
    )
    result = generate_campus_pulse()
    assert all(len(item['word']) >= 2 for item in result)
    assert all('weight' in item for item in result)


@pytest.mark.django_db
def test_generate_pulse_skips_draft_posts(create_user):
    Board = apps.get_model('posts', 'Board')
    Post = apps.get_model('posts', 'Post')
    author = create_user(student_id='PULSE003', username='pulse_draft')
    board = Board.objects.create(name='草稿测试', slug='pulse-draft-test')
    Post.objects.create(
        title='唯一草稿帖子标题',
        body='草稿内容不应出现。',
        author=author, board=board, is_draft=True,
    )
    assert generate_campus_pulse() == []


@pytest.mark.django_db
def test_generate_pulse_sorted_by_frequency(create_user):
    Board = apps.get_model('posts', 'Board')
    Post = apps.get_model('posts', 'Post')
    author = create_user(student_id='PULSE004', username='pulse_freq')
    board = Board.objects.create(name='词频测试', slug='pulse-freq-test')
    Post.objects.create(
        title='编程学习很有趣',
        body='我喜欢编程，编程让我快乐，编程是未来。',
        author=author, board=board, is_draft=False,
    )
    result = generate_campus_pulse()
    assert len(result) >= 1
    weights = [item['weight'] for item in result]
    assert weights == sorted(weights, reverse=True)
