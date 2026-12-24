"""Client for the Gemini API, with an in-memory cache of generated stories."""

import os
import sys
import threading
from contextlib import contextmanager
from time import sleep

from .utils import DEBUG

addon_dir = os.path.dirname(__file__)
vendor_dir = os.path.join(addon_dir, "vendor")

# sys.path is shared by every thread, so only one thread may change it at a time.
# The count lets several API calls run at once: the folder is removed when the last one ends.
_vendor_lock = threading.Lock()
_vendor_users = 0
_vendor_inserted = False  # whether this module put the folder on sys.path


@contextmanager
def vendored_imports():
    """
    Put the bundled 'vendor' folder first on Python's search path, only while inside the block.

    The folder is not left on the path, so that Anki and other add-ons keep importing
    their own versions of libraries that are also bundled here. Imports made inside
    the block stay loaded afterwards.
    """
    global _vendor_users, _vendor_inserted
    with _vendor_lock:
        if _vendor_users == 0 and vendor_dir not in sys.path:
            sys.path.insert(0, vendor_dir)
            _vendor_inserted = True
        _vendor_users += 1

        # Anki has usually imported `google` already (for google.protobuf). Rather than
        # removing it from sys.modules, which can break code that later imports
        # google.protobuf, add the vendored folder to the package's own search path.
        # A namespace package recomputes that path from sys.path, so this is only
        # needed for a regular one.
        google_package = sys.modules.get("google")
        vendored_google = os.path.join(vendor_dir, "google")
        if (
            google_package is not None
            and os.path.isdir(vendored_google)
            and vendored_google not in list(getattr(google_package, "__path__", []))
        ):
            google_package.__path__.append(vendored_google)

    try:
        yield
    finally:
        with _vendor_lock:
            _vendor_users -= 1
            if _vendor_users == 0 and _vendor_inserted:
                sys.path.remove(vendor_dir)
                _vendor_inserted = False


def _gemini_client():
    """Import the bundled Gemini library and return a client using the key from the add-on's .env."""
    try:
        from dotenv import load_dotenv
        from google import genai
    except ImportError as error:
        raise RuntimeError(
            "DeckTales could not load its bundled libraries. Install them into the "
            f"add-on's vendor folder ({vendor_dir}), for example with:\n"
            "pip install --target vendor google-genai python-dotenv"
        ) from error

    # Read the API key from the add-on's own .env file, whatever the working directory
    load_dotenv(os.path.join(addon_dir, ".env"))

    # The client reads the API key from `GOOGLE_API_KEY` or `GEMINI_API_KEY`.
    return genai.Client()


class APICaller:
    """Sends prompts to the Gemini API and remembers the response to each request."""

    def __init__(self):
        self.story_cache = {}  # maps (prompt, model) to the raw API response

    def call(self, prompt: str, model: str, refresh: bool = False) -> str:
        """
        Return the raw API response, calling the API only on a cache miss or a refresh.

        Args:
            prompt: Full prompt to send to the API.
            model: Identifier of the AI model to use.
            refresh: Ignore any stored response and ask the API for a new one.

        Returns:
            The raw response text, in the ##SECTION## format described in prompt.py.
        """
        cache_key = (prompt, model)

        # API call if not cached yet, or if a new story was asked for
        if refresh or cache_key not in self.story_cache:
            if DEBUG:
                # Canned response: lets the UI be tested without using any API quota
                debug_response = """##SELECTED_WORDS##
                選ぶ(えらぶ)
                景色(けしき)
                年寄り(としより)
                決める(きめる)
                迷う(まよう)
                秘密(ひみつ)
                残念(ざんねん)
                糸(いと)
                やり方(やりかた)
                人気(にんき)
                比べ(くらべ)
                伝える(つたえる)
                性格(せいかく)
                汚れる(よごれる)
                壊れる(こわれる)
                苛める(いじめる)
                悪戯(いたずら)
                細い(ほそい)
                探す(さがす)
                酷い(ひどい)
                狭い(せまい)
                西(にし)
                段々(だんだん)
                貸す(かす)

                ##THEME##
                人気の橋を壊す犯人探し

                ##STORY##
                ユキとケンタは酷い(ひどい)話(はなし)を聞(き)きました。公園(こうえん)の西(にし)にある人気(にんき)の小(ちい)さな橋(はし)が、段々(だんだん)と壊れる(こわれる)のです。誰(だれ)かが橋(はし)を苛める(いじめる)ような悪戯(いたずら)をしているのかもしれません。二人(ふたり)は探す(さがす)ことを決める(きめる)ために、現場(げんば)へ行(い)きました。

                橋(はし)のあたりは景色(けしき)が良(よ)く、細い(ほそい)道(みち)がある狭い(せまい)場所(ばしょ)でした。

                年寄り(としより)の女性(じょせい)がそこで釣(つ)りをしていました。ユキは彼女(かのじょ)に尋(たず)ねました。「何(なに)か変(へん)なことを見(み)ましたか。」彼女(かのじょ)の性格(せいかく)は優し(やさし)そうでしたが、質問(しつもん)に答(こた)えるのを迷う(まよう)様子(ようす)を見(み)せました。

                「私(わたし)には秘密(ひみつ)があります」と彼女(かのじょ)は小(ちい)さな声(こえ)で伝え(つたえる)ました。ケンタは足元(あしもと)を見(み)ました。橋(はし)の柱(はしら)に、汚れる(よごれる)た細い(ほそい)糸(いと)が巻(ま)き付(つ)いています。糸(いと)が強(つよ)い力(ちから)で柱(はしら)を引(ひ)っ張(ぱ)っていました。

                「おばあさん、これです！糸(いと)のやり方(やりかた)が変(へん)ですよ」とケンタは言(い)いました。

                年寄り(としより)は顔(かお)を赤(あか)くしました。「ごめんなさい。孫(まご)が貸す(かす)と言(い)った道具(どうぐ)で、どれが一番(いちばん)魚(さかな)を釣(つ)るか比べ(くらべ)ていたのです。この場所(ばしょ)しか選ぶ(えらぶ)ことができませんでした。」

                ユキはそれが酷い(ひどい)悪戯(いたずら)ではなかったことにホッとしました。橋(はし)が壊れる(こわれる)のは残念(ざんねん)ですが、原因(げんいん)はただの競争(きょうそう)でした。"""
                self.story_cache[cache_key] = debug_response
                sleep(3)  # simulate network latency
            else:
                # The library may import more of its bundled dependencies while it
                # works, so the request is made inside the block too
                with vendored_imports():
                    client = _gemini_client()
                    response = client.models.generate_content(
                        model=model,
                        contents=prompt,
                    )

                self.story_cache[cache_key] = response.text

        return self.story_cache[cache_key]
