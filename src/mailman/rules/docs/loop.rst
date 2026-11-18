=============
Posting loops
=============

To avoid a posting loop, Mailman has a rule to check for the existence of a
configurable header, defaulting to ``X-Loop``, with the value of the list's
posting address.

    >>> from mailman.app.lifecycle import create_list
    >>> mlist = create_list('_xtest@example.com')
    >>> from mailman.config import config    
    >>> rule = config.rules['loop']
    >>> print(rule.name)
    loop

The header could be missing, in which case the rule does not match.

    >>> from mailman.testing.helpers import (specialized_message_from_string
    ...   as message_from_string)
    >>> msg = message_from_string("""\
    ... From: aperson@example.com
    ...
    ... An important message.
    ... """)
    >>> rule.check(mlist, msg, {})
    False

The header could be present, but not match the list's posting address.

    >>> msg['X-Loop'] = 'not-this-list@example.com'
    >>> rule.check(mlist, msg, {})
    False

If the header is present and does match the posting address, the rule
matches.

    >>> del msg['X-Loop']
    >>> msg['X-Loop'] = mlist.posting_address
    >>> rule.check(mlist, msg, {})
    True

Even if there are multiple ``X-Loop:`` headers, as long as one with the
posting address exists, the rule matches.

    >>> msg = message_from_string("""\
    ... From: aperson@example.com
    ... X-Loop: not-this-list@example.com
    ... X-Loop: _xtest@example.com
    ... X-Loop: test@example.com
    ...
    ... An important message.
    ... """)
    >>> rule.check(mlist, msg, {})
    True
