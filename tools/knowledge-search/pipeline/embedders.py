"""埋め込み（ベクトル化）の差し替え口。

  none       ベクトルを作らない（全文検索のみ）
  hash       文字 n-gram をハッシュした疑似ベクトル。依存なしで動く。
             **意味検索ではない**（表記の近さを拾うだけ）。配管の確認と、モデル未導入時の代用向け
  st:<名前>  sentence-transformers のモデル（例: st:BAAI/bge-m3）。要 pip install sentence-transformers
"""
import array
import math
import zlib


class HashEmbedder(object):
    name = "hash-v1"
    dim = 512

    def encode(self, texts, kind="passage"):
        out = []
        for t in texts:
            v = [0.0] * self.dim
            s = "".join(t.split())
            for n in (2, 3):
                for i in range(len(s) - n + 1):
                    v[zlib.crc32(s[i:i + n].encode("utf-8")) % self.dim] += 1.0
            norm = math.sqrt(sum(x * x for x in v)) or 1.0
            out.append([x / norm for x in v])
        return out


class STEmbedder(object):
    def __init__(self, model_name, cache_dir=None):
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError:
            raise SystemExit("エラー: sentence-transformers が必要です:\n"
                             "  pip install sentence-transformers")
        self.model = SentenceTransformer(model_name, cache_folder=cache_dir)
        self.name = "st:" + model_name
        get_dim = getattr(self.model, "get_embedding_dimension",
                          getattr(self.model, "get_sentence_embedding_dimension", None))
        self.dim = get_dim()
        # e5 系は接頭辞が要る
        self.e5 = "e5" in model_name.lower()

    def encode(self, texts, kind="passage"):
        if self.e5:
            texts = [("query: " if kind == "query" else "passage: ") + t for t in texts]
        vecs = self.model.encode(texts, normalize_embeddings=True,
                                 show_progress_bar=False)
        return [list(map(float, v)) for v in vecs]


def make(spec, cache_dir=None):
    if spec in (None, "", "none"):
        return None
    if spec == "hash":
        return HashEmbedder()
    if spec.startswith("st:"):
        return STEmbedder(spec[3:], cache_dir)
    raise SystemExit("エラー: 未対応の embedder: %s（none / hash / st:<モデル名>）" % spec)


def to_blob(vec):
    return array.array("f", vec).tobytes()


def from_blob(blob):
    a = array.array("f")
    a.frombytes(blob)
    return a


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))
