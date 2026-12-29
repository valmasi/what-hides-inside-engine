import datetime as dt,unittest
from unittest.mock import MagicMock
from .rules import CHANNEL,rank,schedule,digest,approved,check_date
from .release import channel


class Gates(unittest.TestCase):
    def setUp(self):
        self.day=dt.date(2026,12,29)
        self.yt=MagicMock()
        self.me={'id':CHANNEL,'snippet':{'customUrl':'@WhatHidesInside'},'contentDetails':{'relatedPlaylists':{'uploads':'u'}}}
        self.yt.channels().list().execute.return_value={'items':[self.me]}
        self.yt.playlistItems().list().execute.return_value={'items':[{'contentDetails':{'videoId':'video'}}]}
        self.video={'snippet':{'channelId':CHANNEL,'title':'older','publishedAt':'2026-11-01T16:00:00Z'},'status':{'privacyStatus':'public'}}
        self.yt.videos().list().execute.return_value={'items':[self.video]}

    def test_ok(self):
        channel(self.yt,self.day,'fresh')

    def test_wrong_channel(self):
        self.me['id']='wrong'
        with self.assertRaises(ValueError):channel(self.yt,self.day,'fresh')

    def test_renamed_channel(self):
        self.me['snippet']['customUrl']='@other'
        with self.assertRaises(ValueError):channel(self.yt,self.day,'fresh')

    def test_duplicate(self):
        with self.assertRaises(ValueError):channel(self.yt,self.day,'older')

    def test_posted(self):
        self.video['snippet']['publishedAt']='2026-12-29T01:00:00Z'
        with self.assertRaises(ValueError):channel(self.yt,self.day,'fresh')

    def test_reserved(self):
        self.video['status']={'privacyStatus':'private','publishAt':'2026-12-29T19:00:00Z'}
        with self.assertRaises(ValueError):channel(self.yt,self.day,'fresh')

    def test_missing(self):
        self.yt.videos().list().execute.return_value={'items':[]}
        with self.assertRaises(ValueError):channel(self.yt,self.day,'fresh')

    def test_london(self):
        for month,hour in [(1,19),(7,18),(12,19)]:
            self.assertEqual(schedule(dt.date(2027,month,3)).hour,hour)

    def test_evidence(self):
        check_date('1995-01-01',self.day)
        for source in ('1994-12-31','2026-12-30','undated'):
            with self.assertRaises(ValueError):check_date(source,self.day)

    def test_shortlist(self):
        with self.assertRaises(ValueError):rank([],self.day)
        cs=[dict(year=2021,question='What changed in this story?',slug='topic-'+str(n),scores=[n]*6,date='2021-11-30',
                 lead='https://example.org/story',case='An illustrative internal test for the weighted score.') for n in [3,5,4]]
        self.assertEqual(rank(cs,self.day)[0],(100,5,5,'topic-5'))
        cs[0]['scores'][0]=6
        with self.assertRaises(ValueError):rank(cs,self.day)

    def test_changed_review(self):
        with self.assertRaises(ValueError):approved({'line':'new'},dict(digest=digest({'line':'old'})))

if __name__=='__main__':
    unittest.main()
