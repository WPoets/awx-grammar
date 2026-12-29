#!/usr/bin/env python3
"""Generates syntaxes/awx.tmLanguage.json. Edit this file, not the JSON."""
import json, os
NAME = r"[A-Za-z_@][\w@^-]*(?:\.[\w@^-]+)+"          # dotted service: template.get, loop.@i
FLOW = r"(?:if|and|or|loop|do|cond|switch|while|for|foreach|arr_each|arr_map|arr_filter|arr_reduce)"
TYPES = r"(?:int|num|float|str|bool|comma|get|x|i|s|b|path|arr)"
def inc(*n): return [{"include": x} for x in n]
def cap(**k): return {i[1:]: {"name": v} for i, v in k.items()}
PB, PE = "punctuation.definition.tag.begin.awx", "punctuation.definition.tag.end.awx"

def embedded(tag, attrs, lang, scope, color="entity.name.function.awx"):
    """An AWX tag whose body is another language. `attrs` must match the rest of the opening tag."""
    return {
        "begin": r"(\[)(" + tag + r")(?![\w.-])" + attrs,
        "beginCaptures": cap(_1=PB, _2=color),
        "end": r"(/\])|(\[/)(\2)(\])",
        "endCaptures": cap(_1=PE, _2=PB, _3=color, _4=PE),
        "name": "meta.embedded.block.awx",
        "patterns": [
            {"begin": r"\G", "end": r"(?=/\])|(\])", "endCaptures": cap(_1=PE),
             "name": "meta.tag.awx", "patterns": inc("#attributes")},
            {"begin": r"(?<=\])", "end": r"(?=\[/(?:" + tag + r")\])", "contentName": lang + ".embedded.awx",
             "patterns": inc("#comment", "#embedded", "#tag", "#close") + inc(*scope)},
        ],
    }

repo = {
    "comment": {"begin": r"//\*", "end": r"\*//", "name": "comment.block.awx",
                "beginCaptures": cap(_0="punctuation.definition.comment.begin.awx"),
                "endCaptures": cap(_0="punctuation.definition.comment.end.awx")},
    "embedded": {"patterns": [
        embedded(r"mysqli(?:\.[\w-]+)+", "", "source.sql", ["#sql-string", "source.sql"]),
        embedded(r"templates\.add", r"(?=\s+styles\b)", "source.css", ["source.css"]),
        embedded(r"fields|query\.posts_builder", r"(?=[\s\]])", "source.json", ["#data-tag", "#data-close", "source.json"], "variable.other.property.awx"),
    ]},
    "tag": {
        "begin": r"(\[)(?:(" + FLOW + r"(?:\.[\w@^-]+)+)|(" + NAME + r"))(?![\w-])",
        "beginCaptures": cap(_1=PB, _2="keyword.control.awx", _3="entity.name.function.awx"),
        "end": r"/?\]", "endCaptures": cap(_0=PE),
        "name": "meta.tag.awx", "patterns": inc("#attributes")},
    # Closers of embedded blocks are left out on purpose: the block's own `end` has to consume them.
    "close": {
        "match": r"(\[/)(?!mysqli\.|templates\.add\]|query\.posts_builder\])(?:(" + FLOW + r"(?:\.[\w@^-]+)+)|(" + NAME + r"))(\])",
        "name": "meta.tag.awx",
        "captures": cap(_1=PB, _2="keyword.control.awx", _3="entity.name.function.awx", _4=PE)},
    "close-late": {
        "match": r"(\[/)(mysqli\.[\w.-]+|templates\.add|query\.posts_builder)(\])",
        "name": "meta.tag.awx",
        "captures": cap(_1=PB, _2="entity.name.function.awx", _3=PE)},
    # Awesome's SPA scripts use their own type, which the HTML grammar would print as plain text.
    "spa-script": {
        "begin": r"(<)(script)(?=[^>]*spa/axn)", "beginCaptures": cap(_1="punctuation.definition.tag.begin.html", _2="entity.name.tag.html"),
        "end": r"(</)(script)\s*(>)", "endCaptures": cap(_1="punctuation.definition.tag.begin.html", _2="entity.name.tag.html", _3="punctuation.definition.tag.end.html"),
        "name": "meta.embedded.block.spa.awx",
        "patterns": [
            {"begin": r"\G", "end": r">", "endCaptures": cap(_0="punctuation.definition.tag.end.html"), "patterns": inc("text.html.basic#attribute")},
            {"begin": r"(?<=>)", "end": r"(?=</script)", "contentName": "source.js", "patterns": inc("source.js")},
        ]},
    # Undotted tags such as [config], [sections new], [title _value="x" /] build arrays.
    "data-tag": {
        "begin": r"(\[)([A-Za-z_][\w-]*)(?=\s+[\w\"'{]|\s*/?\])", "beginCaptures": cap(_1=PB, _2="variable.other.property.awx"),
        "end": r"/?\]", "endCaptures": cap(_0=PE),
        "name": "meta.tag.data.awx", "patterns": inc("#attributes")},
    "data-close": {
        "match": r"(\[/)(?!fields\])([A-Za-z_][\w-]*)(\])", "name": "meta.tag.data.awx",
        "captures": cap(_1=PB, _2="variable.other.property.awx", _3=PE)},
    "attributes": {"patterns": [
        {"include": "#comment"},
        {"match": r"(?<![\w.])(c\.[\w-]+)\s*(=)", "captures": cap(_1="keyword.control.condition.awx", _2="punctuation.separator.key-value.awx")},
        {"match": r"(?<![\w.])(m\.[\w-]+)\s*(=)", "captures": cap(_1="support.function.modifier.awx", _2="punctuation.separator.key-value.awx")},
        {"match": r"(?<![\w.])(o\.[\w-]+)\s*(=)", "captures": cap(_1="storage.modifier.output.awx", _2="punctuation.separator.key-value.awx")},
        {"match": r"([A-Za-z_@][\w.@:-]*)\s*(=)", "captures": cap(_1="entity.other.attribute-name.awx", _2="punctuation.separator.key-value.awx")},
        {"include": "#string-double"}, {"include": "#string-single"}, {"include": "#interpolation"},
        {"match": r"\b(" + TYPES + r")(:)(-?\d+(?:\.\d+)?)(?![\w.])", "captures": cap(_1="storage.type.cast.awx", _2="punctuation.separator.cast.awx", _3="constant.numeric.awx")},
        {"match": r"\b(" + TYPES + r")(:)(true|false|yes|no|null)(?![\w.])", "captures": cap(_1="storage.type.cast.awx", _2="punctuation.separator.cast.awx", _3="constant.language.awx")},
        {"match": r"\b(" + TYPES + r")(:)([^\s\]\"'/{]*)", "captures": cap(_1="storage.type.cast.awx", _2="punctuation.separator.cast.awx", _3="string.unquoted.awx")},
        {"match": r"(?<![\w.])-?\d+(?:\.\d+)?(?![\w.])", "name": "constant.numeric.awx"},
        {"match": r"(?<![\w.])(?:yes|no|true|false|null)(?![\w.])", "name": "constant.language.awx"},
        {"match": r"@?[A-Za-z_][\w@-]*(?:\.[\w@-]+)+", "name": "variable.other.path.awx"},
        {"match": r"(?<==)[^\s\]\"'/{]+", "name": "string.unquoted.awx"},
    ]},
    "string-double": {"begin": r'"', "end": r'"', "name": "string.quoted.double.awx", "patterns": inc("#cast-in-string", "#interpolation")},
    "string-single": {"begin": r"'", "end": r"'", "name": "string.quoted.single.awx", "patterns": inc("#cast-in-string", "#interpolation")},
    "cast-in-string": {"match": r"(?<=[\"'])(" + TYPES + r")(:)(?=\S)", "captures": cap(_1="storage.type.cast.awx", _2="punctuation.separator.cast.awx")},
    # The stock SQL grammar matches '...' in one go, which would hide AWX tags inside LIKE patterns.
    "sql-string": {"begin": "'", "end": "'", "name": "string.quoted.single.sql", "patterns": inc("#tag")},
    "interpolation": {
        "match": r"(\{\{?)([\w.@-]+)((?:\s[^{}]*)?)(\}\}?)", "name": "meta.interpolation.awx",
        "captures": cap(_1="punctuation.definition.template-expression.begin.awx", _2="variable.other.interpolated.awx", _4="punctuation.definition.template-expression.end.awx")},
}
grammar = {
    "$schema": "https://raw.githubusercontent.com/martinring/tmlanguage/master/tmlanguage.json",
    "displayName": "Awesome Enterprise", "name": "awx", "scopeName": "text.html.awx",
    "fileTypes": ["awx"], "aliases": ["awesome", "awesome-enterprise"],
    "injections": {
        # Real parser runs before any host language, so AWX wins inside HTML attributes, JS and CSS.
        "L:text.html.awx - meta.tag.awx - meta.tag.data.awx - comment.block.awx": {"patterns": inc("#comment", "#embedded", "#tag", "#close")},
        "L:text.html.awx - meta.tag.awx - meta.tag.data.awx - comment.block.awx - source.js - source.css - source.sql - source.json - string": {"patterns": inc("#data-tag", "#data-close")},
        "R:text.html.awx - meta.tag.awx - comment.block.awx - meta.embedded.block.awx": {"patterns": inc("#close-late")},
    },
    "patterns": inc("#comment", "#embedded", "#tag", "#close", "#data-tag", "#data-close", "#spa-script", "text.html.basic"),
    "repository": repo,
}
os.makedirs("syntaxes", exist_ok=True)
json.dump(grammar, open("syntaxes/awx.tmLanguage.json", "w"), indent=2, ensure_ascii=False)
