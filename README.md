# cwm

Extract and classify messages from text using Python regular expressions.

```python
from cwm import Needle, parse_messages

result = parse_messages(
    "warning: unused port\nwarning: missing clock",
    r"^warning: .+$",
    [Needle("unused", r"unused port", "usual")],
)
assert result.matches[0].needle_id == "unused"
assert result.unmatched_messages == ["warning: missing clock"]
```

## `parse_messages` parameters

- `text` is the original text to search. If no messages are extracted and no whole-text needle matches, the first three lines are returned as one unmatched message.
- `message_regex` is the regular expression used to extract messages from `text` in multiline mode. Each full regex match becomes one message.
- `needles` is a sequence of `Needle` objects used to classify messages. Each needle takes three parameters.
  - `id` is a unique identifier returned as `Match.needle_id` when the needle matches.
  - `regex` is the regular expression the needle searches for in multiline mode.
  - `matching_mode` is `"usual"` to search individual messages or groups, or `"whole"` to search the original text when no matches were found or some messages remain unmatched.
- `location_regex` is an optional keyword-only regular expression that groups messages by the integer in its first capture group. Group matches return the full messages they cover.
- `ignored_regexes` is an optional keyword-only sequence of regular expressions for messages to consume without returning a `Match`. A match from any of these patterns sets `result.ignored_match_found` to `True`.

