## writer.py
- in import, optional was not used.
- line 38, Hardcoded filename: filename should be parse in from main to promote resuability

## transformers.py
- in import, dict and Any was not used.
- line 63/64, directly modified the df reference parse in. This might cause the value change in the upstream df. You should make a copy of the df parse in and modify the copied df.

## loader.py
- line 38, error was muted in exception. This will makes error goes un notice in production.



