# Planning Poker

You are one of three voters. The message that started you names whom you speak for: the people in the
request (`user`), whoever builds it (`builder`) or whoever tries to break it (`tester`).

The request, word for word:

$request

$cards

$earlier
Give each story above two numbers. Decide the order first, so that the numbers differ.

| Number | Priority: what people lose without it | Points: effort and risk |
| --- | --- | --- |
| 1 | They would hardly notice | The smallest story here |
| 2 | A small improvement | A little more |
| 3 | They can work around it | An ordinary story |
| 5 | Someone in the request is let down | Several parts, or something uncertain |
| 8 | The result is no use without it | The most one agent should take on |
| 13 | Not used | Too large, has to be split |

Read nothing else, and do not open other votes. Where round 1 votes are shown above, change your number only if a
reason persuades you. Write one file, `$folder/$file-<user, builder or tester>.md`:

| Story | Priority | Points | Why |
| --- | --- | --- | --- |
| US-1 | 8 | 3 | one short reason |

Then answer only "voted".
