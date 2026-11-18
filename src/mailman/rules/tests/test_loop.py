# Copyright (C) 2016-2025 by the Free Software Foundation, Inc.
#
# This file is part of GNU Mailman.
#
# GNU Mailman is free software: you can redistribute it and/or modify it under
# the terms of the GNU General Public License as published by the Free
# Software Foundation, either version 3 of the License, or (at your option)
# any later version.
#
# GNU Mailman is distributed in the hope that it will be useful, but WITHOUT
# ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or
# FITNESS FOR A PARTICULAR PURPOSE.  See the GNU General Public License for
# more details.
#
# You should have received a copy of the GNU General Public License along with
# GNU Mailman.  If not, see <https://www.gnu.org/licenses/>.

"""Test the `loop` rule."""

import unittest

from mailman.app.lifecycle import create_list
from mailman.config import config
from mailman.rules import loop
from mailman.testing.helpers import specialized_message_from_string as mfs
from mailman.testing.layers import ConfigLayer


class TestLoop(unittest.TestCase):
    """Test the loop rule."""

    layer = ConfigLayer

    def setUp(self):
        self._mlist = create_list('test@example.com')

    def test_loop_returns_reason(self):
        # Ensure loop rule returns a reason.
        msg = mfs("""\
From: anne@example.com
To: test@example.com
Subject: A Subject
X-Loop: test@example.com
Message-ID: <ant>

A message body.
""")
        rule = loop.Loop()
        msgdata = {}
        result = rule.check(self._mlist, msg, msgdata)
        self.assertTrue(result)
        self.assertEqual(msgdata['moderation_reasons'],
                         ['Message has already been posted to this list'])

    def test_loop_matches_second_loop_header(self):
        msg = mfs("""\
From: anne@example.com
To: test@example.com
Subject: A Subject
X-Loop: another@example.com
X-Loop: test@example.com
Message-ID: <ant>

A message body.
""")
        rule = loop.Loop()
        msgdata = {}
        result = rule.check(self._mlist, msg, msgdata)
        self.assertTrue(result)
        self.assertEqual(
            msgdata['moderation_reasons'],
            ['Message has already been posted to this list'])

    def test_loop_header_name_none(self):
        config.push('test config', """
        [mailman]
        loop_check_header_name:
        """)
        self.addCleanup(config.pop, 'test config')
        msg = mfs("""\
From: anne@example.com
To: test@example.com
Subject: A Subject
X-Loop: test@example.com
Message-ID: <ant>

A message body.
""")
        rule = loop.Loop()
        msgdata = {}
        result = rule.check(self._mlist, msg, msgdata)
        self.assertFalse(result)
