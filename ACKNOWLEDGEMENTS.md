# Acknowledgements

SimoFlow includes open-source software. The notices below are reproduced as
their licences require.

## Handy

https://github.com/cjpais/Handy (commit e95d488)

```
MIT License

Copyright (c) 2025 CJ Pais

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Speech engine

The speech engine is compiled into the app from the `transcribe-cpp-sys` crate.
Each component below is licensed under the MIT License, with the same
permission notice and disclaimer as the Handy licence above, and carries its
own copyright line:

- **transcribe.cpp** — https://github.com/handy-computer/transcribe.cpp
  Copyright (c) 2026 The transcribe.cpp authors
- **ggml** — https://github.com/ggml-org/ggml
  Copyright (c) 2023-2026 The ggml authors
- **Silero VAD** — https://github.com/snakers4/silero-vad (also the model
  shipped as `resources/models/silero-vad-v6.2-F32.gguf`)
  Copyright (c) 2020-present Silero Team
- **miniz** — https://github.com/richgel999/miniz
  Copyright 2013-2014 RAD Game Tools and Valve Software
  Copyright 2010-2014 Rich Geldreich and Tenacious Software LLC
  All Rights Reserved.

## Noto Sans CJK

https://github.com/notofonts/noto-cjk — a subset ships as
`src/assets/fonts/cjk-subset.woff2`. Copyright 2014-2021 Adobe
(http://www.adobe.com/), with Reserved Font Name 'Source'. Licensed under the
SIL Open Font License, Version 1.1 (https://openfontlicense.org). The full
licence text is embedded in the font file.
