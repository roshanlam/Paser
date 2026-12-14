### Navigation
  * [3.15.3 documentation](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/index.html) » 
  * [The Python standard library](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/index.html) »
  * [Internet Data Handling](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/netdata.html) »
  * [`json` — JSON encoder and decoder](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html)
  * Theme  Auto Light Dark |


#  `json` — JSON encoder and decoder[¶](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#module-json "Link to this heading")
**Source code:** [Lib/json/__init__.py](https://github.com/python/cpython/tree/3.15/Lib/json/__init__.py)
[JSON (JavaScript Object Notation)](https://json.org), specified by [**RFC 7159**](https://datatracker.ietf.org/doc/html/rfc7159.html) (which obsoletes [**RFC 4627**](https://datatracker.ietf.org/doc/html/rfc4627.html)) and by [ECMA-404](https://ecma-international.org/publications-and-standards/standards/ecma-404/), is a lightweight data interchange format inspired by [JavaScript](https://en.wikipedia.org/wiki/JavaScript) object literal syntax (although it is not a strict subset of JavaScript [[1]](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#rfc-errata) ).
Note
The term “object” in the context of JSON processing in Python can be ambiguous. All values in Python are objects. In JSON, an object refers to any data wrapped in curly braces, similar to a Python dictionary.
Warning
Be cautious when parsing JSON data from untrusted sources. A malicious JSON string may cause the decoder to consume considerable CPU and memory resources. Limiting the size of data to be parsed is recommended.
This module exposes an API familiar to users of the standard library [`marshal`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/marshal.html#module-marshal "marshal: Convert Python objects to streams of bytes and back \(with different constraints\).") and [`pickle`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/pickle.html#module-pickle "pickle: Convert Python objects to streams of bytes and back.") modules.
Encoding basic Python object hierarchies:

```
>>> importjson
>>> json.dumps(['foo', {'bar': ('baz', None, 1.0, 2)}])
'["foo", {"bar": ["baz", null, 1.0, 2]}]'
>>> print(json.dumps("\"foo\bar"))
"\"foo\bar"
>>> print(json.dumps('\u1234'))
"\u1234"
>>> print(json.dumps('\\'))
"\\"
>>> print(json.dumps({"c": 0, "b": 0, "a": 0}, sort_keys=True))
{"a": 0, "b": 0, "c": 0}
>>> fromioimport StringIO
>>> io = StringIO()
>>> json.dump(['streaming API'], io)
>>> io.getvalue()
'["streaming API"]'

```

Compact encoding:

```
>>> importjson
>>> json.dumps([1, 2, 3, {'4': 5, '6': 7}], separators=(',', ':'))
'[1,2,3,{"4":5,"6":7}]'

```

Pretty printing:

```
>>> importjson
>>> print(json.dumps({'6': 7, '4': 5}, sort_keys=True, indent=4))
{
    "4": 5,
    "6": 7
}

```

Customizing JSON object encoding:

```
>>> importjson
>>> defcustom_json(obj):
...     if isinstance(obj, complex):
...         return {'__complex__': True, 'real': obj.real, 'imag': obj.imag}
...     raise TypeError(f'Cannot serialize object of {type(obj)}')
...
>>> json.dumps(1 + 2j, default=custom_json)
'{"__complex__": true, "real": 1.0, "imag": 2.0}'

```

Decoding JSON:

```
>>> importjson
>>> json.loads('["foo", {"bar":["baz", null, 1.0, 2]}]')
['foo', {'bar': ['baz', None, 1.0, 2]}]
>>> json.loads('"\\"foo\\bar"')
'"foo\x08ar'
>>> fromioimport StringIO
>>> io = StringIO('["streaming API"]')
>>> json.load(io)
['streaming API']

```

Customizing JSON object decoding:

```
>>> importjson
>>> defas_complex(dct):
...     if '__complex__' in dct:
...         return complex(dct['real'], dct['imag'])
...     return dct
...
>>> json.loads('{"__complex__": true, "real": 1, "imag": 2}',
...     object_hook=as_complex)
(1+2j)
>>> importdecimal
>>> json.loads('1.1', parse_float=decimal.Decimal)
Decimal('1.1')
>>> json.loads('{"name": "point", "coords": [[1, 2], [3, 4]]}',
...     array_hook=tuple)
{'name': 'point', 'coords': ((1, 2), (3, 4))}
>>> json.loads('{"name": "point", "coords": [1, 2]}',
...     object_pairs_hook=frozendict, array_hook=tuple)
frozendict({'name': 'point', 'coords': (1, 2)})

```

Extending [`JSONEncoder`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#json.JSONEncoder "json.JSONEncoder"):

```
>>> importjson
>>> classComplexEncoder(json.JSONEncoder):
...     defdefault(self, obj):
...         if isinstance(obj, complex):
...             return [obj.real, obj.imag]
...         # Let the base class default method raise the TypeError
...         return super().default(obj)
...
>>> json.dumps(2 + 1j, cls=ComplexEncoder)
'[2.0, 1.0]'
>>> ComplexEncoder().encode(2 + 1j)
'[2.0, 1.0]'
>>> list(ComplexEncoder().iterencode(2 + 1j))
['[2.0', ', 1.0', ']']

```

Using `json` from the shell to validate and pretty-print:

```
$ echo '{"json":"obj"}' | python -m json
{
    "json": "obj"
}
$ echo '{1.2:3.4}' | python -m json
Expecting property name enclosed in double quotes: line 1 column 2 (char 1)

```

See [Command-line interface](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#json-commandline) for detailed documentation.
Note
JSON is a subset of [YAML](https://yaml.org/) 1.2. The JSON produced by this module’s default settings (in particular, the default _separators_ value) is also a subset of YAML 1.0 and 1.1. This module can thus also be used as a YAML serializer.
Note
This module’s encoders and decoders preserve input and output order by default. Order is only lost if the underlying containers are unordered.
## Basic Usage[¶](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#basic-usage "Link to this heading") 

json.dump(_obj_ , _fp_ , _*_ , _skipkeys =False_, _ensure_ascii =True_, _check_circular =True_, _allow_nan =True_, _cls =None_, _indent =None_, _separators =None_, _default =None_, _sort_keys =False_, _** kw_)[¶](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#json.dump "Link to this definition") 
    
Serialize _obj_ as a JSON formatted stream to _fp_ (a `.write()`-supporting [file-like object](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/glossary.html#term-file-like-object)) using this [Python-to-JSON conversion table](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#py-to-json-table).
Note
Unlike [`pickle`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/pickle.html#module-pickle "pickle: Convert Python objects to streams of bytes and back.") and [`marshal`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/marshal.html#module-marshal "marshal: Convert Python objects to streams of bytes and back \(with different constraints\)."), JSON is not a framed protocol, so trying to serialize multiple objects with repeated calls to `dump()` using the same _fp_ will result in an invalid JSON file. 

Parameters: 
    
  * **obj** ([_object_](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/functions.html#object "object")) – The Python object to be serialized.
  * **fp** ([file-like object](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/glossary.html#term-file-like-object)) – The file-like object _obj_ will be serialized to. The `json` module always produces [`str`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/stdtypes.html#str "str") objects, not [`bytes`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/stdtypes.html#bytes "bytes") objects, therefore `fp.write()` must support `str` input.
  * **skipkeys** ([_bool_](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/functions.html#bool "bool")) – If `True`, keys that are not of a basic type ([`str`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/stdtypes.html#str "str"), [`int`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/functions.html#int "int"), [`float`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/functions.html#float "float"), `bool`, `None`) will be skipped instead of raising a [`TypeError`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/exceptions.html#TypeError "TypeError"). Default `False`.
  * **ensure_ascii** ([_bool_](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/functions.html#bool "bool")) – If `True` (the default), the output is guaranteed to have all incoming non-ASCII and non-printable characters escaped. If `False`, all characters will be outputted as-is, except for the characters that must be escaped: quotation mark, reverse solidus, and the control characters U+0000 through U+001F.
  * **check_circular** ([_bool_](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/functions.html#bool "bool")) – If `False`, the circular reference check for container types is skipped and a circular reference will result in a [`RecursionError`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/exceptions.html#RecursionError "RecursionError") (or worse). Default `True`.
  * **allow_nan** ([_bool_](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/functions.html#bool "bool")) – If `False`, serialization of out-of-range [`float`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/functions.html#float "float") values (`nan`, `inf`, `-inf`) will result in a [`ValueError`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/exceptions.html#ValueError "ValueError"), in strict compliance with the JSON specification. If `True` (the default), their JavaScript equivalents (`NaN`, `Infinity`, `-Infinity`) are used.
  * **cls** (a [`JSONEncoder`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#json.JSONEncoder "json.JSONEncoder") subclass) – If set, a custom JSON encoder with the [`default()`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#json.JSONEncoder.default "json.JSONEncoder.default") method overridden, for serializing into custom datatypes. If `None` (the default), `JSONEncoder` is used.
  * **indent** ([_int_](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/functions.html#int "int") _|_[_str_](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/stdtypes.html#str "str") _|_[_None_](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/constants.html#None "None")) – If a positive integer or string, JSON array elements and object members will be pretty-printed with that indent level. A positive integer indents that many spaces per level; a string (such as `"\t"`) is used to indent each level. If zero, negative, or `""` (the empty string), only newlines are inserted. If `None` (the default), no newlines are inserted.
  * **separators** ([_tuple_](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/stdtypes.html#tuple "tuple") _|_[_None_](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/constants.html#None "None")) – A two-tuple: `(item_separator, key_separator)`. If `None` (the default), _separators_ defaults to `(', ', ': ')` if _indent_ is `None`, and `(',', ': ')` otherwise. For the most compact JSON, specify `(',', ':')` to eliminate whitespace.
  * **default** ([callable](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/glossary.html#term-callable) | None) – A function that is called for objects that can’t otherwise be serialized. It should return a JSON encodable version of the object or raise a [`TypeError`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/exceptions.html#TypeError "TypeError"). If `None` (the default), `TypeError` is raised.
  * **sort_keys** ([_bool_](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/functions.html#bool "bool")) – If `True`, dictionaries will be outputted sorted by key. Default `False`.


Note
Keys in key/value pairs of JSON are always of the type [`str`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/stdtypes.html#str "str"). When a dictionary is converted into JSON, all the keys of the dictionary are converted to strings. As a result of this, if a dictionary is converted into JSON and then back into a dictionary, the dictionary may not equal the original one. That is, `loads(dumps(x)) != x` if x has non-string keys. _sort_keys_ sorts the keys before they are converted to strings, so numeric keys are sorted by value, not by their string representation.
Changed in version 3.2: Allow strings for _indent_ in addition to integers.
Changed in version 3.4: Use `(',', ': ')` as default if _indent_ is not `None`.
Changed in version 3.6: All optional parameters are now [keyword-only](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/glossary.html#keyword-only-parameter). 

json.dumps(_obj_ , _*_ , _skipkeys =False_, _ensure_ascii =True_, _check_circular =True_, _allow_nan =True_, _cls =None_, _indent =None_, _separators =None_, _default =None_, _sort_keys =False_, _** kw_)[¶](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#json.dumps "Link to this definition") 
    
Serialize _obj_ to a JSON formatted [`str`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/stdtypes.html#str "str") using this [conversion table](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#py-to-json-table). The arguments have the same meaning as in [`dump()`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#json.dump "json.dump"). 

json.load(_fp_ , _*_ , _cls =None_, _object_hook =None_, _parse_float =None_, _parse_int =None_, _parse_constant =None_, _object_pairs_hook =None_, _array_hook =None_, _** kw_)[¶](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#json.load "Link to this definition") 
    
Deserialize _fp_ to a Python object using the [JSON-to-Python conversion table](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#json-to-py-table). 

Parameters: 
    
  * **fp** ([file-like object](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/glossary.html#term-file-like-object)) – A `.read()`-supporting [text file](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/glossary.html#term-text-file) or [binary file](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/glossary.html#term-binary-file) containing the JSON document to be deserialized.
  * **cls** (a [`JSONDecoder`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#json.JSONDecoder "json.JSONDecoder") subclass) – If set, a custom JSON decoder. Additional keyword arguments to `load()` will be passed to the constructor of _cls_. If `None` (the default), `JSONDecoder` is used.
  * **object_hook** ([callable](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/glossary.html#term-callable) | None) – If set, a function that is called with the result of any JSON object literal decoded (a [`dict`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/stdtypes.html#dict "dict")). The return value of this function will be used instead of the `dict`. This feature can be used to implement custom decoders, for example [JSON-RPC](https://www.jsonrpc.org) class hinting. Default `None`.
  * **object_pairs_hook** ([callable](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/glossary.html#term-callable) | None) – If set, a function that is called with the result of any JSON object literal decoded with an ordered list of pairs. The return value of this function will be used instead of the [`dict`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/stdtypes.html#dict "dict"). This feature can be used to implement custom decoders. If _object_hook_ is also set, _object_pairs_hook_ takes priority. Default `None`.
  * **array_hook** ([callable](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/glossary.html#term-callable) | None) – If set, a function that is called with the result of any JSON array literal decoded as a Python list. The return value of this function will be used instead of the [`list`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/stdtypes.html#list "list"). This feature can be used to implement custom decoders. Default `None`.
  * **parse_float** ([callable](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/glossary.html#term-callable) | None) – If set, a function that is called with the string of every JSON float to be decoded. If `None` (the default), it is equivalent to `float(num_str)`. This can be used to parse JSON floats into custom datatypes, for example [`decimal.Decimal`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/decimal.html#decimal.Decimal "decimal.Decimal").
  * **parse_int** ([callable](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/glossary.html#term-callable) | None) – If set, a function that is called with the string of every JSON int to be decoded. If `None` (the default), it is equivalent to `int(num_str)`. This can be used to parse JSON integers into custom datatypes, for example [`float`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/functions.html#float "float").
  * **parse_constant** ([callable](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/glossary.html#term-callable) | None) – If set, a function that is called with one of the following strings: `'-Infinity'`, `'Infinity'`, or `'NaN'`. This can be used to raise an exception if invalid JSON numbers are encountered. Default `None`.



Raises: 
    
  * [**JSONDecodeError**](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#json.JSONDecodeError "json.JSONDecodeError") – When the data being deserialized is not a valid JSON document.
  * [**UnicodeDecodeError**](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/exceptions.html#UnicodeDecodeError "UnicodeDecodeError") – When the data being deserialized does not contain UTF-8, UTF-16 or UTF-32 encoded data.


Changed in version 3.1: 
  * Added the optional _object_pairs_hook_ parameter.
  * _parse_constant_ doesn’t get called on ‘null’, ‘true’, ‘false’ anymore.


Changed in version 3.6: 
  * All optional parameters are now [keyword-only](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/glossary.html#keyword-only-parameter).
  * _fp_ can now be a [binary file](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/glossary.html#term-binary-file). The input encoding should be UTF-8, UTF-16 or UTF-32.


Changed in version 3.11: The default _parse_int_ of [`int()`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/functions.html#int "int") now limits the maximum length of the integer string via the interpreter’s [integer string conversion length limitation](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/stdtypes.html#int-max-str-digits) to help avoid denial of service attacks.
Changed in version 3.15: Added the optional _array_hook_ parameter. 

json.loads(_s_ , _*_ , _cls =None_, _object_hook =None_, _parse_float =None_, _parse_int =None_, _parse_constant =None_, _object_pairs_hook =None_, _array_hook =None_, _** kw_)[¶](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#json.loads "Link to this definition") 
    
Identical to [`load()`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#json.load "json.load"), but instead of a file-like object, deserialize _s_ (a [`str`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/stdtypes.html#str "str"), [`bytes`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/stdtypes.html#bytes "bytes") or [`bytearray`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/stdtypes.html#bytearray "bytearray") instance containing a JSON document) to a Python object using this [conversion table](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#json-to-py-table).
Changed in version 3.6: _s_ can now be of type [`bytes`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/stdtypes.html#bytes "bytes") or [`bytearray`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/stdtypes.html#bytearray "bytearray"). The input encoding should be UTF-8, UTF-16 or UTF-32.
Changed in version 3.9: The keyword argument _encoding_ has been removed.
## Encoders and Decoders[¶](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#encoders-and-decoders "Link to this heading") 

class json.JSONDecoder(_*_ , _object_hook =None_, _parse_float =None_, _parse_int =None_, _parse_constant =None_, _strict =True_, _object_pairs_hook =None_, _array_hook =None_)[¶](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#json.JSONDecoder "Link to this definition") 
    
Simple JSON decoder.
Performs the following translations in decoding by default:  
| JSON  | Python  |  
| --- | --- |  
| object  | dict  |  
| array  | list  |  
| string  | str  |  
| number (int)  | int  |  
| number (real)  | float  |  
| true  | True  |  
| false  | False  |  
| null  | None  |  
It also understands `NaN`, `Infinity`, and `-Infinity` as their corresponding `float` values, which is outside the JSON spec.
_object_hook_ is an optional function that will be called with the result of every JSON object decoded and its return value will be used in place of the given [`dict`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/stdtypes.html#dict "dict"). This can be used to provide custom deserializations (e.g. to support [JSON-RPC](https://www.jsonrpc.org) class hinting).
_object_pairs_hook_ is an optional function that will be called with the result of every JSON object decoded with an ordered list of pairs. The return value of _object_pairs_hook_ will be used instead of the [`dict`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/stdtypes.html#dict "dict"). This feature can be used to implement custom decoders. If _object_hook_ is also defined, the _object_pairs_hook_ takes priority.
Changed in version 3.1: Added support for _object_pairs_hook_.
_array_hook_ is an optional function that will be called with the result of every JSON array decoded as a list. The return value of _array_hook_ will be used instead of the [`list`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/stdtypes.html#list "list"). This feature can be used to implement custom decoders.
Changed in version 3.15: Added support for _array_hook_.
_parse_float_ is an optional function that will be called with the string of every JSON float to be decoded. By default, this is equivalent to `float(num_str)`. This can be used to use another datatype or parser for JSON floats (e.g. [`decimal.Decimal`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/decimal.html#decimal.Decimal "decimal.Decimal")).
_parse_int_ is an optional function that will be called with the string of every JSON int to be decoded. By default, this is equivalent to `int(num_str)`. This can be used to use another datatype or parser for JSON integers (e.g. [`float`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/functions.html#float "float")).
_parse_constant_ is an optional function that will be called with one of the following strings: `'-Infinity'`, `'Infinity'`, `'NaN'`. This can be used to raise an exception if invalid JSON numbers are encountered.
If _strict_ is false (`True` is the default), then control characters will be allowed inside strings. Control characters in this context are those with character codes in the 0–31 range, including `'\t'` (tab), `'\n'`, `'\r'` and `'\0'`.
If the data being deserialized is not a valid JSON document, a [`JSONDecodeError`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#json.JSONDecodeError "json.JSONDecodeError") will be raised.
Changed in version 3.6: All parameters are now [keyword-only](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/glossary.html#keyword-only-parameter). 

decode()[¶](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#json.JSONDecoder.decode "Link to this definition") 
    
Return the Python representation of _s_ (a [`str`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/stdtypes.html#str "str") instance containing a JSON document).
[`JSONDecodeError`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#json.JSONDecodeError "json.JSONDecodeError") will be raised if the given JSON document is not valid. 

raw_decode()[¶](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#json.JSONDecoder.raw_decode "Link to this definition") 
    
Decode a JSON document from _s_ (a [`str`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/stdtypes.html#str "str") beginning with a JSON document) and return a 2-tuple of the Python representation and the index in _s_ where the document ended.
This can be used to decode a JSON document from a string that may have extraneous data at the end. 

class json.JSONEncoder(_*_ , _skipkeys =False_, _ensure_ascii =True_, _check_circular =True_, _allow_nan =True_, _sort_keys =False_, _indent =None_, _separators =None_, _default =None_)[¶](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#json.JSONEncoder "Link to this definition") 
    
Extensible JSON encoder for Python data structures.
Supports the following objects and types by default:  
| Python  | JSON  |  
| --- | --- |  
| dict, frozendict  | object  |  
| list, tuple  | array  |  
| str  | string  |  
| int, float, int- & float-derived Enums  | number  |  
| True  | true  |  
| False  | false  |  
| None  | null  |  
Changed in version 3.4: Added support for int- and float-derived Enum classes.
Changed in version 3.15: Added support for [`frozendict`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/stdtypes.html#frozendict "frozendict").
To extend this to recognize other objects, subclass and implement a [`default()`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#json.JSONEncoder.default "json.JSONEncoder.default") method with another method that returns a serializable object for `o` if possible, otherwise it should call the superclass implementation (to raise [`TypeError`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/exceptions.html#TypeError "TypeError")).
If _skipkeys_ is false (the default), a [`TypeError`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/exceptions.html#TypeError "TypeError") will be raised when trying to encode keys that are not [`str`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/stdtypes.html#str "str"), [`int`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/functions.html#int "int"), [`float`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/functions.html#float "float"), [`bool`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/functions.html#bool "bool") or `None`. If _skipkeys_ is true, such items are simply skipped.
If _ensure_ascii_ is true (the default), the output is guaranteed to have all incoming non-ASCII and non-printable characters escaped. If _ensure_ascii_ is false, all characters will be output as-is, except for the characters that must be escaped: quotation mark, reverse solidus, and the control characters U+0000 through U+001F.
If _check_circular_ is true (the default), then lists, dicts, and custom encoded objects will be checked for circular references during encoding to prevent an infinite recursion (which would cause a [`RecursionError`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/exceptions.html#RecursionError "RecursionError")). Otherwise, no such check takes place.
If _allow_nan_ is true (the default), then `NaN`, `Infinity`, and `-Infinity` will be encoded as such. This behavior is not JSON specification compliant, but is consistent with most JavaScript based encoders and decoders. Otherwise, it will be a [`ValueError`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/exceptions.html#ValueError "ValueError") to encode such floats.
If _sort_keys_ is true (default: `False`), then the output of dictionaries will be sorted by key; this is useful for regression tests to ensure that JSON serializations can be compared on a day-to-day basis.
If _indent_ is a non-negative integer or string, then JSON array elements and object members will be pretty-printed with that indent level. An indent level of 0, negative, or `""` will only insert newlines. `None` (the default) selects the most compact representation. Using a positive integer indent indents that many spaces per level. If _indent_ is a string (such as `"\t"`), that string is used to indent each level.
Changed in version 3.2: Allow strings for _indent_ in addition to integers.
If specified, _separators_ should be an `(item_separator, key_separator)` tuple. The default is `(', ', ': ')` if _indent_ is `None` and `(',', ': ')` otherwise. To get the most compact JSON representation, you should specify `(',', ':')` to eliminate whitespace.
Changed in version 3.4: Use `(',', ': ')` as default if _indent_ is not `None`.
If specified, _default_ should be a function that gets called for objects that can’t otherwise be serialized. It should return a JSON encodable version of the object or raise a [`TypeError`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/exceptions.html#TypeError "TypeError"). If not specified, `TypeError` is raised.
Changed in version 3.6: All parameters are now [keyword-only](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/glossary.html#keyword-only-parameter). 

default()[¶](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#json.JSONEncoder.default "Link to this definition") 
    
Implement this method in a subclass such that it returns a serializable object for _o_ , or calls the base implementation (to raise a [`TypeError`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/exceptions.html#TypeError "TypeError")).
For example, to support arbitrary iterators, you could implement `default()` like this:

```
defdefault(self, o):
   try:
       iterable = iter(o)
   except TypeError:
       pass
   else:
       return list(iterable)
   # Let the base class default method raise the TypeError
   return super().default(o)

```


encode()[¶](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#json.JSONEncoder.encode "Link to this definition") 
    
Return a JSON string representation of a Python data structure, _o_. For example:

```
>>> json.JSONEncoder().encode({"foo": ["bar", "baz"]})
'{"foo": ["bar", "baz"]}'

```


iterencode()[¶](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#json.JSONEncoder.iterencode "Link to this definition") 
    
Encode the given object, _o_ , and yield each string representation as available. For example:

```
for chunk in json.JSONEncoder().iterencode(bigobject):
    mysocket.write(chunk)

```

## Exceptions[¶](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#exceptions "Link to this heading") 

exception json.JSONDecodeError(_msg_ , _doc_ , _pos_)[¶](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#json.JSONDecodeError "Link to this definition") 
    
Subclass of [`ValueError`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/exceptions.html#ValueError "ValueError") with the following additional attributes:     
The unformatted error message.     
The JSON document being parsed.     
The start index of _doc_ where parsing failed. 

lineno[¶](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#json.JSONDecodeError.lineno "Link to this definition") 
    
The line corresponding to _pos_.     
The column corresponding to _pos_.
Added in version 3.5.
## Standard Compliance and Interoperability[¶](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#standard-compliance-and-interoperability "Link to this heading")
The JSON format is specified by [**RFC 7159**](https://datatracker.ietf.org/doc/html/rfc7159.html) and by [ECMA-404](https://ecma-international.org/publications-and-standards/standards/ecma-404/). This section details this module’s level of compliance with the RFC. For simplicity, [`JSONEncoder`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#json.JSONEncoder "json.JSONEncoder") and [`JSONDecoder`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#json.JSONDecoder "json.JSONDecoder") subclasses, and parameters other than those explicitly mentioned, are not considered.
This module does not comply with the RFC in a strict fashion, implementing some extensions that are valid JavaScript but not valid JSON. In particular:
  * Infinite and NaN number values are accepted and output;
  * Repeated names within an object are accepted, and only the value of the last name-value pair is used.


Since the RFC permits RFC-compliant parsers to accept input texts that are not RFC-compliant, this module’s deserializer is technically RFC-compliant under default settings.
### Character Encodings[¶](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#character-encodings "Link to this heading")
The RFC requires that JSON be represented using either UTF-8, UTF-16, or UTF-32, with UTF-8 being the recommended default for maximum interoperability.
As permitted, though not required, by the RFC, this module’s serializer sets _ensure_ascii=True_ by default, thus escaping the output so that the resulting strings only contain printable ASCII characters.
Other than the _ensure_ascii_ parameter, this module is defined strictly in terms of conversion between Python objects and [`Unicode strings`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/stdtypes.html#str "str"), and thus does not otherwise directly address the issue of character encodings.
The RFC prohibits adding a byte order mark (BOM) to the start of a JSON text, and this module’s serializer does not add a BOM to its output. The RFC permits, but does not require, JSON deserializers to ignore an initial BOM in their input. This module’s deserializer raises a [`ValueError`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/exceptions.html#ValueError "ValueError") when an initial BOM is present.
The RFC does not explicitly forbid JSON strings which contain byte sequences that don’t correspond to valid Unicode characters (e.g. unpaired UTF-16 surrogates), but it does note that they may cause interoperability problems. By default, this module accepts and outputs (when present in the original [`str`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/stdtypes.html#str "str")) code points for such sequences.
### Infinite and NaN Number Values[¶](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#infinite-and-nan-number-values "Link to this heading")
The RFC does not permit the representation of infinite or NaN number values. Despite that, by default, this module accepts and outputs `Infinity`, `-Infinity`, and `NaN` as if they were valid JSON number literal values:

```
>>> # Neither of these calls raises an exception, but the results are not valid JSON
>>> json.dumps(float('-inf'))
'-Infinity'
>>> json.dumps(float('nan'))
'NaN'
>>> # Same when deserializing
>>> json.loads('-Infinity')
-inf
>>> json.loads('NaN')
nan

```

In the serializer, the _allow_nan_ parameter can be used to alter this behavior. In the deserializer, the _parse_constant_ parameter can be used to alter this behavior.
### Repeated Names Within an Object[¶](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#repeated-names-within-an-object "Link to this heading")
The RFC specifies that the names within a JSON object should be unique, but does not mandate how repeated names in JSON objects should be handled. By default, this module does not raise an exception; instead, it ignores all but the last name-value pair for a given name:

```
>>> weird_json = '{"x": 1, "x": 2, "x": 3}'
>>> json.loads(weird_json)
{'x': 3}

```

The _object_pairs_hook_ parameter can be used to alter this behavior.
### Top-level Non-Object, Non-Array Values[¶](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#top-level-non-object-non-array-values "Link to this heading")
The old version of JSON specified by the obsolete [**RFC 4627**](https://datatracker.ietf.org/doc/html/rfc4627.html) required that the top-level value of a JSON text must be either a JSON object or array (Python [`dict`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/stdtypes.html#dict "dict") or [`list`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/stdtypes.html#list "list")), and could not be a JSON null, boolean, number, or string value. [**RFC 7159**](https://datatracker.ietf.org/doc/html/rfc7159.html) removed that restriction, and this module does not and has never implemented that restriction in either its serializer or its deserializer.
Regardless, for maximum interoperability, you may wish to voluntarily adhere to the restriction yourself.
### Implementation Limitations[¶](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#implementation-limitations "Link to this heading")
Some JSON deserializer implementations may set limits on:
  * the size of accepted JSON texts
  * the maximum level of nesting of JSON objects and arrays
  * the range and precision of JSON numbers
  * the content and maximum length of JSON strings


This module does not impose any such limits beyond those of the relevant Python datatypes themselves or the Python interpreter itself.
When serializing to JSON, beware any such limitations in applications that may consume your JSON. In particular, it is common for JSON numbers to be deserialized into IEEE 754 double precision numbers and thus subject to that representation’s range and precision limitations. This is especially relevant when serializing Python [`int`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/builtins/functions.html#int "int") values of extremely large magnitude, or when serializing instances of “exotic” numerical types such as [`decimal.Decimal`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/decimal.html#decimal.Decimal "decimal.Decimal").
## Command-line interface[¶](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#module-json.tool "Link to this heading")
**Source code:** [Lib/json/tool.py](https://github.com/python/cpython/tree/3.15/Lib/json/tool.py)
The `json` module can be invoked as a script via `python -m json` to validate and pretty-print JSON objects. The `json.tool` submodule implements this interface.
If the optional `infile` and `outfile` arguments are not specified, [`sys.stdin`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/sys.html#sys.stdin "sys.stdin") and [`sys.stdout`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/sys.html#sys.stdout "sys.stdout") will be used respectively:

```
$ echo '{"json": "obj"}' | python -m json
{
    "json": "obj"
}
$ echo '{1.2:3.4}' | python -m json
Expecting property name enclosed in double quotes: line 1 column 2 (char 1)

```

Changed in version 3.5: The output is now in the same order as the input. Use the [`--sort-keys`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#cmdoption-json-sort-keys) option to sort the output of dictionaries alphabetically by key.
Changed in version 3.14: The `json` module may now be directly executed as `python -m json`. For backwards compatibility, invoking the CLI as `python -m json.tool` remains supported.
### Command-line options[¶](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#command-line-options "Link to this heading") 

infile[¶](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#cmdoption-json-arg-infile "Link to this definition") 
    
The JSON file to be validated or pretty-printed:

```
$ python -m json mp_films.json
[
    {
        "title": "And Now for Something Completely Different",
        "year": 1971
    },
    {
        "title": "Monty Python and the Holy Grail",
        "year": 1975
    }
]

```

If _infile_ is not specified, read from [`sys.stdin`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/sys.html#sys.stdin "sys.stdin"). 

outfile[¶](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#cmdoption-json-arg-outfile "Link to this definition") 
    
Write the output of the _infile_ to the given _outfile_. Otherwise, write it to [`sys.stdout`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/sys.html#sys.stdout "sys.stdout"). 

--sort-keys[¶](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#cmdoption-json-sort-keys "Link to this definition") 
    
Sort the output of dictionaries alphabetically by key.
Added in version 3.5. 

--no-ensure-ascii[¶](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#cmdoption-json-no-ensure-ascii "Link to this definition") 
    
Disable escaping of non-ascii characters, see [`json.dumps()`](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#json.dumps "json.dumps") for more information.
Added in version 3.9. 

--json-lines[¶](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#cmdoption-json-json-lines "Link to this definition") 
    
Parse every input line as separate JSON object.
Added in version 3.8. 

--indent--tab--no-indent--compact[¶](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#cmdoption-json-indent "Link to this definition") 
    
Mutually exclusive options for whitespace control.
Added in version 3.9. 

--help[¶](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#cmdoption-json-h "Link to this definition") 
    
Show the help message.
Footnotes
### [Table of Contents](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/contents.html)
  * [`json` — JSON encoder and decoder](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html)
    * [Encoders and Decoders](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#encoders-and-decoders)
    * [Standard Compliance and Interoperability](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#standard-compliance-and-interoperability)
      * [Character Encodings](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#character-encodings)
      * [Infinite and NaN Number Values](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#infinite-and-nan-number-values)
      * [Repeated Names Within an Object](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#repeated-names-within-an-object)
      * [Top-level Non-Object, Non-Array Values](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#top-level-non-object-non-array-values)
      * [Implementation Limitations](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#implementation-limitations)
    * [Command-line interface](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#module-json.tool)
      * [Command-line options](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html#command-line-options)


#### Previous topic
[`email.iterators`: Iterators](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/email.iterators.html "previous chapter")
#### Next topic
[`mailbox` — Manipulate mailboxes in various formats](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/mailbox.html "next chapter")
### This page


### Navigation
  * [3.15.3 documentation](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/index.html) » 
  * [The Python standard library](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/index.html) »
  * [Internet Data Handling](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/netdata.html) »
  * [`json` — JSON encoder and decoder](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_ebc3a7c71f3cbc58713cfaeed9905c43.html)
  * Theme  Auto Light Dark |


© [Copyright](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/copyright.html) 2001 Python Software Foundation. This page is licensed under the Python Software Foundation License Version 2. Examples, recipes, and other code in the documentation are additionally licensed under the Zero Clause BSD License. See [History and License](file:///license.html) for more information. The Python Software Foundation is a non-profit corporation. [Please donate.](https://www.python.org/psf/donations/) Last updated on Dec 14, 2026 (13:24 UTC). [Found a bug](file:///bugs.html)? Created using [Sphinx](https://www.sphinx-doc.org/) 9.1.1. 
  *[*]: Keyword-only parameters separator (PEP 3102)
