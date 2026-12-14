"""Offline excerpts of the original collection workflow. No HTTP client or credential input."""
from datetime import datetime, timedelta, timezone
import re

KST = timezone(timedelta(hours=9))
REGIONS = {
    'KR': ('한국', 'ko', '"모여봐요 동물의 숲"|모동숲|"동물의 숲 뉴 호라이즌스"'),
    'JP': ('일본', 'ja', '"あつまれ どうぶつの森"|あつ森|"あつまれどうぶつの森"'),
    'US': ('미국', 'en', '"Animal Crossing New Horizons"|ACNH'),
    'GB': ('영국', 'en', '"Animal Crossing New Horizons"|ACNH'),
    'FR': ('프랑스', 'fr', '"Animal Crossing New Horizons"|ACNH|"Animal Crossing Nouvelle Horizon"'),
    'TW': ('대만', 'zh-Hant', '"集合啦！動物森友會"|動物森友會|動森'),
}
MATCH = re.compile(r'모여\s*봐요\s*동물의\s*숲|모동숲|동물의\s*숲|あつ\s*森|あつまれ\s*どうぶつの森|どうぶつの森|動物森友[會会]|动物森友会|動森|动森|animal\s*crossing|\bacnh\b', re.I)
STRONG = re.compile(r'모여\s*봐요\s*동물의\s*숲|모동숲|동물의\s*숲.{0,12}뉴\s*호라이즌|あつ\s*森|あつまれ\s*どうぶつの森|集合啦.{0,3}動物森友[會会]|動物森友[會会]|动物森友会|動森|动森|animal\s*crossing\W*new\s*horizons|\bacnh\b', re.I)
OTHER = re.compile(r'\bpocket\s*camp\b|\bnew\s*leaf\b|\bcity\s*folk\b|\bwild\s*world\b|포켓\s*캠프|튀어나와요|ポケ森|とびだせ|口袋露營|口袋露营', re.I)
def fmt_utc(value):
    return value.astimezone(timezone.utc).isoformat().replace('+00:00', 'Z')


def year_in_korea(value):
    return datetime.fromisoformat(value.replace('Z', '+00:00')).astimezone(KST).year

def game_flag(title, description, tags):
    text = '\n'.join([title or '', description or '', *tags])
    name = STRONG.search(text)
    if name and not (OTHER.search(title or '') and not STRONG.search(title or '')):
        return 'new_horizons_clue', name.group()
    if OTHER.search(title or ''):
        return 'other_edition_in_title', OTHER.search(title).group()
    clue = MATCH.search(text)
    return ('franchise_clue', clue.group()) if clue else ('unconfirmed', None)


def search_parameters(item):
    params = dict(part='snippet', type='video', maxResults=50, order='relevance',
                  q=item['query'], regionCode=item['region_code'], relevanceLanguage=item['language'],
                  publishedAfter=item['published_after_utc'], publishedBefore=item['published_before_utc'],
                  fields='nextPageToken,items(id/videoId,snippet/publishedAt)')
    if item['next_token']:
        params['pageToken'] = item['next_token']
    return params


class RequestPlan:
    @staticmethod
    def call(endpoint, **params):
        return endpoint, params


def get_video_batch(ids):
    return ids, RequestPlan.call('videos', part='snippet,contentDetails,statistics,status,topicDetails', id=','.join(ids),
                         fields='items(id,snippet(publishedAt,title,description,tags,channelId,channelTitle,defaultLanguage,defaultAudioLanguage,categoryId,liveBroadcastContent),contentDetails(duration,caption,regionRestriction),statistics(viewCount,likeCount,commentCount),status(privacyStatus,license,madeForKids),topicDetails/topicCategories)')

def worker_threads(row):
    vid, token = row['video_id'], row['next_token']
    params = dict(part='snippet,replies', videoId=vid, maxResults=100, order='time', textFormat='plainText',
                  fields='nextPageToken,items(id,snippet(totalReplyCount,topLevelComment(id,snippet(videoId,parentId,textOriginal,textDisplay,likeCount,publishedAt,updatedAt))),replies/comments(id,snippet(videoId,parentId,textOriginal,textDisplay,likeCount,publishedAt,updatedAt)))')
    if token:
        params['pageToken'] = token
    return row, RequestPlan.call('commentThreads', **params)


def worker_replies(row):
    params = dict(part='snippet', parentId=row['parent_id'], maxResults=100, textFormat='plainText',
                  fields='nextPageToken,items(id,snippet(videoId,parentId,textOriginal,textDisplay,likeCount,publishedAt,updatedAt))')
    if row['next_token']:
        params['pageToken'] = row['next_token']
    return row, RequestPlan.call('comments', **params)
