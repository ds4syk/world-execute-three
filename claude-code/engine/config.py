"""Global constants and paths for the "Marginalia" PV (Claude Code version B)."""
from pathlib import Path

W, H = 1280, 720
FPS = 24
TOTAL_FRAMES = 5086
DURATION = 211.9

ROOT = Path(__file__).resolve().parent.parent
WORLD = ROOT.parent
ASSETS = WORLD / "assets" / "zipzip"
WEB = WORLD / "assets" / "web"
INPUT = WORLD / "input"
SHARED = WORLD / "shared"
SONG = INPUT / "song.mp3"
TIMING = INPUT / "timing.json"
AUDIO_FEATURES = SHARED / "data" / "audio_features.json"
CHAR_SRC = ASSETS / "claude-zipzippipe.jpg"
CACHE = ROOT / "cache"
OUT = ROOT / "out"

# Fonts
F_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
F_SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
F_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
F_MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
F_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_LABEL = str(SHARED / "fonts" / "SpaceMono-Bold.ttf")
F_CJK = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc"
F_CJK_B = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
F_CJK_SANS = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"

# Art panel geometry
STAGE_TOP = 58
STAGE_BOTTOM = 540
LYRIC_TOP, LYRIC_BOTTOM = 550, 676
LYRIC_X0, LYRIC_X1 = 44, 1236

# Colors (paper / orange / ink; small amount of olive and blue-grey allowed)
PAPER = (240, 230, 208)
PAPER_L = (247, 240, 224)
PAPER_D = (227, 214, 188)
PAPER_SHADOW = (196, 179, 148)
INK = (27, 23, 19)
INK_SOFT = (58, 50, 42)
INK_MUTED = (109, 96, 80)
ORANGE = (217, 119, 87)
ORANGE_D = (196, 95, 60)
ORANGE_L = (232, 157, 128)
OLIVE = (122, 127, 90)
# The reader ("you") is coded consistently in blue-grey ink, a blue-grey
# bookmark and a reader's hand; Claude herself stays orange.
YOU_INK = (52, 78, 90)
YOU_BLUE = (96, 122, 132)
YOU_PALE = (176, 192, 198)
BLUE = (109, 125, 128)
MUTED = (183, 169, 143)
GREY_PAPER = (205, 194, 172)
TERM_BG = (27, 23, 19)
TERM_BG2 = (33, 28, 24)
TERM_TEXT = (239, 230, 210)
TERM_DIM = (141, 130, 116)
ERROR = (196, 65, 48)
WHITE = (255, 255, 255)
