#!/usr/bin/env python3
"""Generate pipeline.ipynb — a complete end-to-end educational math video pipeline.

Uses nbformat to build cells properly, avoiding all string-nesting issues.
"""

import json
from pathlib import Path

try:
    import nbformat
    USE_NBFORMAT = True
except ImportError:
    USE_NBFORMAT = False

cells = []


def md(source: str):
    cells.append({"cell_type": "markdown", "metadata": {}, "source": source.strip()})


def code(source: str):
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": source.strip(),
    })


# ======================================================================
md(
    "# Pipeline : Vidéo pédagogique sur les erreurs mathématiques\n\n"
    "Ce notebook génère automatiquement une courte vidéo éducative en français\n"
    "à partir d'une description d'erreur courante d'élève."
)

# ======================================================================
# CELL 1 — Imports & configuration
# ======================================================================
code(
    '# ============================================================\n'
    '# CELL 1 — Imports & configuration\n'
    '# ============================================================\n'
    'import os\n'
    'import sys\n'
    'import json\n'
    'import subprocess\n'
    'import shutil\n'
    'import textwrap\n'
    'import re\n'
    'from pathlib import Path\n'
    '\n'
    '# --------------- Output paths ---------------\n'
    'PROJECT_DIR = Path.cwd()\n'
    'OUTPUT_DIR = PROJECT_DIR / "output"\n'
    'OUTPUT_DIR.mkdir(exist_ok=True)\n'
    '\n'
    'SCENE_PY         = OUTPUT_DIR / "scene.py"\n'
    'VIDEO_PATH       = OUTPUT_DIR / "video.mp4"\n'
    'AUDIO_PATH       = OUTPUT_DIR / "audio.mp3"\n'
    'FINAL_PATH       = OUTPUT_DIR / "final.mp4"\n'
    'SCRIPT_JSON_PATH = OUTPUT_DIR / "script.json"\n'
    '\n'
    '# --------------- LLM CLI choice ---------------\n'
    '# Options: "claude" or "codex"\n'
    'LLM_CLI = "claude"\n'
    '\n'
    '# --------------- Azure TTS ---------------\n'
    'AZURE_SPEECH_KEY    = os.environ.get("AZURE_SPEECH_KEY", "")\n'
    'AZURE_SPEECH_REGION = os.environ.get("AZURE_SPEECH_REGION", "")\n'
    'VOICE_NAME          = "fr-FR-DeniseNeural"\n'
    '\n'
    '# --------------- Mock mode detection ---------------\n'
    'def _cli_available(name: str) -> bool:\n'
    '    return shutil.which(name) is not None\n'
    '\n'
    'LLM_AVAILABLE    = _cli_available(LLM_CLI)\n'
    'AZURE_AVAILABLE  = bool(AZURE_SPEECH_KEY and AZURE_SPEECH_REGION)\n'
    'FFMPEG_AVAILABLE = _cli_available("ffmpeg")\n'
    '\n'
    'MOCK_MODE = not LLM_AVAILABLE or not AZURE_AVAILABLE\n'
    '\n'
    'print(f"LLM CLI ({LLM_CLI}): {\'OK\' if LLM_AVAILABLE else \'MISSING -> mock mode\'}")\n'
    'print(f"Azure TTS:          {\'OK\' if AZURE_AVAILABLE else \'MISSING -> mock mode\'}")\n'
    'print(f"ffmpeg:             {\'OK\' if FFMPEG_AVAILABLE else \'MISSING -> moviepy fallback\'}")\n'
    'print(f"MOCK_MODE:          {MOCK_MODE}")\n'
    'print(f"Output directory:   {OUTPUT_DIR}")\n'
)

# ======================================================================
# CELL 2 — User input
# ======================================================================
code(
    '# ============================================================\n'
    '# CELL 2 — User input\n'
    '# ============================================================\n'
    'MISTAKE_TEXT = "Some students believe that sin(6x) = 6 sin(x) cos(x)."\n'
)

# ======================================================================
# CELL 3 — Full script generation (LLM call)
# ======================================================================

# Build mock script as a Python dict literal string
mock_script_dict = {
    "title": "sin(6x) n'est pas 6 sin(x) cos(x)",
    "mistake": "Certains eleves croient que sin(6x) = 6 sin(x) cos(x).",
    "segments": [
        {
            "name": "Hook",
            "target_seconds": 8,
            "narration": "Est-ce que sin de 6x est vraiment egal a 6 sin x cos x ? Beaucoup d'eleves le pensent. Voyons si c'est vrai.",
            "on_screen": ["Vrai ou faux ?"],
            "math_latex": ["\\sin(6x) = 6\\sin(x)\\cos(x)", "?"],
            "visual_notes": ["Afficher la formule avec un point d'interrogation"]
        },
        {
            "name": "Why_tempting",
            "target_seconds": 15,
            "narration": "Cette erreur vient d'une confusion avec la formule du sinus double. On sait que sin de 2x egale 2 sin x cos x. Certains eleves generalisent en remplacant 2 par 6, ce qui donne 6 sin x cos x. Mais c'est faux.",
            "on_screen": ["Formule connue :", "Generalisation incorrecte :"],
            "math_latex": ["\\sin(2x) = 2\\sin(x)\\cos(x)", "\\sin(6x) \\neq 6\\sin(x)\\cos(x)"],
            "visual_notes": ["Montrer la vraie formule puis la fausse barree"]
        },
        {
            "name": "Counterexample",
            "target_seconds": 22,
            "narration": "Prenons x egal pi sur 6. Calculons sin de 6 fois pi sur 6, c'est sin de pi, qui vaut 0. Maintenant calculons 6 sin pi sur 6 cos pi sur 6. Sin de pi sur 6 vaut un demi. Cos de pi sur 6 vaut racine de 3 sur 2. Le produit donne 6 fois un demi fois racine 3 sur 2, soit 3 racine 3 sur 2. Zero n'est pas egal a 3 racine 3 sur 2. L'egalite est fausse.",
            "on_screen": ["Contre-exemple : x = pi/6", "Resultat :"],
            "math_latex": [
                "x = \\frac{\\pi}{6}",
                "\\sin(6 \\cdot \\frac{\\pi}{6}) = \\sin(\\pi) = 0",
                "6\\sin\\frac{\\pi}{6}\\cos\\frac{\\pi}{6} = 6 \\cdot \\frac{1}{2} \\cdot \\frac{\\sqrt{3}}{2} = \\frac{3\\sqrt{3}}{2}",
                "0 \\neq \\frac{3\\sqrt{3}}{2}"
            ],
            "visual_notes": ["Calcul etape par etape, resultat en rouge"]
        },
        {
            "name": "Correct_rule",
            "target_seconds": 30,
            "narration": "La bonne approche est d'utiliser la formule sin de 2x egale 2 sin x cos x en posant un changement de variable. On ecrit sin de 6x comme sin de 2 fois 3x. Donc sin de 6x egale 2 sin 3x cos 3x. On ne peut pas simplifier davantage sans developper sin 3x et cos 3x. Retenez : la formule du sinus double ne se generalise pas en multipliant simplement le coefficient. Il faut toujours revenir a sin de 2u egale 2 sin u cos u, avec u egal 3x ici.",
            "on_screen": ["Regle correcte :", "Modele mental :"],
            "math_latex": [
                "\\sin(6x) = \\sin(2 \\cdot 3x)",
                "= 2\\sin(3x)\\cos(3x)",
                "\\sin(2u) = 2\\sin(u)\\cos(u)",
                "u = 3x"
            ],
            "visual_notes": ["Encadrer la formule correcte en vert"]
        }
    ]
}

mock_script_str = json.dumps(mock_script_dict, indent=4, ensure_ascii=False)
# We need this as a Python literal inside the cell source — use repr-style
# but actually we'll just inline the JSON and use json.loads

cell3_source = (
    '# ============================================================\n'
    '# CELL 3 — Full script generation (LLM call)\n'
    '# ============================================================\n'
    '\n'
    '_PROMPT_TEMPLATE = (\n'
    '    "Tu es un professeur de mathematiques experimente qui cree des videos pedagogiques courtes.\\n"\n'
    '    "\\n"\n'
    '    "Voici une erreur courante d\'eleve :\\n"\n'
    '    "\\"{mistake}\\\"\\n"\n'
    '    "\\n"\n'
    '    "Genere un script video en FRANCAIS STRICT (aucun mot anglais dans le contenu pedagogique).\\n"\n'
    '    "\\n"\n'
    '    "Structure pedagogique obligatoire :\\n"\n'
    '    "- Hook (5-10 s) : accroche, poser la question\\n"\n'
    '    "- Why_tempting (10-20 s) : pourquoi l\'erreur est tentante\\n"\n'
    '    "- Counterexample (15-30 s) : contre-exemple ou point de rupture\\n"\n'
    '    "- Correct_rule (20-40 s) : regle correcte et modele mental\\n"\n'
    '    "\\n"\n'
    '    "Duree totale : 60-110 secondes.\\n"\n'
    '    "\\n"\n'
    '    "Reponds UNIQUEMENT avec du JSON valide, sans texte avant ni apres, suivant EXACTEMENT ce schema :\\n"\n'
    '    "\\n"\n'
    '    "{{\\n"\n'
    '    "  \\\"title\\\": \\\"titre court en francais\\\",\\n"\n'
    '    "  \\\"mistake\\\": \\\"enonce de l\'erreur en francais\\\",\\n"\n'
    '    "  \\\"segments\\\": [\\n"\n'
    '    "    {{\\n"\n'
    '    "      \\\"name\\\": \\\"Hook\\\",\\n"\n'
    '    "      \\\"target_seconds\\\": 8,\\n"\n'
    '    "      \\\"narration\\\": \\\"texte complet de la narration en francais\\\",\\n"\n'
    '    "      \\\"on_screen\\\": [\\\"texte ecran 1\\\"],\\n"\n'
    '    "      \\\"math_latex\\\": [\\\"\\\\\\\\sin(6x)\\\"],\\n"\n'
    '    "      \\\"visual_notes\\\": [\\\"instruction visuelle courte\\\"]\\n"\n'
    '    "    }},\\n"\n'
    '    "    ... (Why_tempting, Counterexample, Correct_rule)\\n"\n'
    '    "  ]\\n"\n'
    '    "}}\\n"\n'
    '    "\\n"\n'
    '    "IMPORTANT :\\n"\n'
    '    "- Les noms de segment doivent etre exactement : Hook, Why_tempting, Counterexample, Correct_rule\\n"\n'
    '    "- Tout le contenu pedagogique doit etre en francais.\\n"\n'
    '    "- Le LaTeX doit etre valide pour Manim MathTex.\\n"\n'
    '    "- Reponds UNIQUEMENT avec le JSON, rien d\'autre.\\n"\n'
    ')\n'
    '\n'
    'SCRIPT_GENERATION_PROMPT = _PROMPT_TEMPLATE.format(mistake=MISTAKE_TEXT)\n'
    '\n'
    '\n'
    '# --------------- Mock script (used when LLM unavailable) ---------------\n'
    '_MOCK_SCRIPT_JSON = ' + repr(json.dumps(mock_script_dict, ensure_ascii=False)) + '\n'
    '\n'
    'MOCK_SCRIPT = json.loads(_MOCK_SCRIPT_JSON)\n'
    '\n'
    '\n'
    'def call_llm(prompt: str) -> str:\n'
    '    """Call the configured LLM CLI and return raw stdout."""\n'
    '    if LLM_CLI == "claude":\n'
    '        cmd = ["claude", "-p", prompt, "--output-format", "text"]\n'
    '    elif LLM_CLI == "codex":\n'
    '        cmd = ["codex", "--quiet", "--approval-mode", "full-auto", prompt]\n'
    '    else:\n'
    '        raise ValueError(f"Unknown LLM_CLI: {LLM_CLI}")\n'
    '\n'
    '    result = subprocess.run(\n'
    '        cmd, capture_output=True, text=True, timeout=120\n'
    '    )\n'
    '    if result.returncode != 0:\n'
    '        raise RuntimeError(\n'
    '            f"LLM CLI failed (rc={result.returncode}):\\n{result.stderr[:500]}"\n'
    '        )\n'
    '    return result.stdout.strip()\n'
    '\n'
    '\n'
    'def extract_json(raw: str) -> dict:\n'
    '    """Extract the first JSON object from LLM output (handles markdown fences)."""\n'
    '    m = re.search(r"```(?:json)?\\s*\\n?(\\{.*?\\})\\s*```", raw, re.DOTALL)\n'
    '    if m:\n'
    '        return json.loads(m.group(1))\n'
    '    start = raw.find("{")\n'
    '    end = raw.rfind("}")\n'
    '    if start != -1 and end != -1:\n'
    '        return json.loads(raw[start:end+1])\n'
    '    raise ValueError("No JSON object found in LLM output.")\n'
    '\n'
    '\n'
    '# --------------- Generate or mock ---------------\n'
    'if LLM_AVAILABLE and not MOCK_MODE:\n'
    '    print("Appel du LLM pour generer le script...")\n'
    '    raw_output = call_llm(SCRIPT_GENERATION_PROMPT)\n'
    '    script_data = extract_json(raw_output)\n'
    '    print("Script genere par le LLM.")\n'
    'else:\n'
    '    print("Mode MOCK : utilisation du script integre.")\n'
    '    script_data = MOCK_SCRIPT\n'
    '\n'
    '# Save to disk\n'
    'SCRIPT_JSON_PATH.write_text(json.dumps(script_data, ensure_ascii=False, indent=2), encoding="utf-8")\n'
    'print(f"Script sauvegarde dans {SCRIPT_JSON_PATH}")\n'
    'print(json.dumps(script_data, ensure_ascii=False, indent=2)[:1000])\n'
)
cells.append({
    "cell_type": "code",
    "execution_count": None,
    "metadata": {},
    "outputs": [],
    "source": cell3_source,
})

# ======================================================================
# CELL 4 — JSON validation
# ======================================================================
code(
    '# ============================================================\n'
    '# CELL 4 — JSON validation\n'
    '# ============================================================\n'
    '\n'
    'REQUIRED_SEGMENT_NAMES = {"Hook", "Why_tempting", "Counterexample", "Correct_rule"}\n'
    'REQUIRED_SEGMENT_FIELDS = {"name", "target_seconds", "narration", "on_screen", "math_latex", "visual_notes"}\n'
    '\n'
    '\n'
    'def validate_script(data: dict) -> None:\n'
    '    errors = []\n'
    '\n'
    '    for field in ("title", "mistake", "segments"):\n'
    '        if field not in data:\n'
    '            errors.append(f"Champ manquant au niveau racine : \'{field}\'")\n'
    '\n'
    '    if "segments" not in data:\n'
    '        raise ValueError("\\n".join(errors))\n'
    '\n'
    '    segments = data["segments"]\n'
    '    if not isinstance(segments, list) or len(segments) != 4:\n'
    '        errors.append(f"Il faut exactement 4 segments, trouve : {len(segments) if isinstance(segments, list) else type(segments)}")\n'
    '\n'
    '    found_names = set()\n'
    '    total_seconds = 0\n'
    '\n'
    '    for i, seg in enumerate(segments):\n'
    '        if not isinstance(seg, dict):\n'
    '            errors.append(f"Segment {i} n\'est pas un objet JSON.")\n'
    '            continue\n'
    '\n'
    '        for f in REQUIRED_SEGMENT_FIELDS:\n'
    '            if f not in seg:\n'
    '                errors.append(f"Segment {i} (\'{seg.get(\'name\', \'?\')}\') : champ manquant \'{f}\'")\n'
    '\n'
    '        name = seg.get("name", "")\n'
    '        found_names.add(name)\n'
    '\n'
    '        ts = seg.get("target_seconds", 0)\n'
    '        if not isinstance(ts, (int, float)) or ts <= 0:\n'
    '            errors.append(f"Segment {i} (\'{name}\') : target_seconds invalide ({ts})")\n'
    '        else:\n'
    '            total_seconds += ts\n'
    '\n'
    '        for lf in ("on_screen", "math_latex", "visual_notes"):\n'
    '            val = seg.get(lf)\n'
    '            if val is not None and not isinstance(val, list):\n'
    '                errors.append(f"Segment {i} (\'{name}\') : \'{lf}\' doit etre une liste.")\n'
    '\n'
    '    missing_names = REQUIRED_SEGMENT_NAMES - found_names\n'
    '    if missing_names:\n'
    '        errors.append(f"Segments manquants : {missing_names}")\n'
    '\n'
    '    if total_seconds < 30:\n'
    '        errors.append(f"Duree totale trop courte : {total_seconds}s")\n'
    '    if total_seconds > 180:\n'
    '        errors.append(f"Duree totale trop longue : {total_seconds}s")\n'
    '\n'
    '    if errors:\n'
    '        raise ValueError("Erreurs de validation :\\n" + "\\n".join(f"  - {e}" for e in errors))\n'
    '\n'
    '    print(f"Script valide -- {len(segments)} segments, duree totale ~ {total_seconds}s")\n'
    '    print(f"  Titre : {data[\'title\']}")\n'
    '    for seg in segments:\n'
    '        print(f"  - {seg[\'name\']} ({seg[\'target_seconds\']}s)")\n'
    '\n'
    '\n'
    'validate_script(script_data)\n'
)

# ======================================================================
# CELL 5 — Manim code generation (LLM call)
# ======================================================================

# Build mock manim code as a separate string that we'll embed via repr()
mock_manim_code = r'''from manim import *

class MistakeVideo(Scene):
    def construct(self):
        # ===== HOOK (8s) =====
        title = Text("Vrai ou faux ?", font_size=48, color=YELLOW)
        formula_q = MathTex(r"\sin(6x) = 6\sin(x)\cos(x)", font_size=44)
        qmark = MathTex(r"?", font_size=72, color=YELLOW)
        title.to_edge(UP)
        formula_q.next_to(title, DOWN, buff=1.0)
        qmark.next_to(formula_q, RIGHT, buff=0.5)

        self.play(Write(title), run_time=1.5)
        self.play(FadeIn(formula_q), FadeIn(qmark), run_time=2.0)
        self.wait(4.5)
        self.play(FadeOut(title), FadeOut(formula_q), FadeOut(qmark), run_time=1.0)

        # ===== WHY_TEMPTING (15s) =====
        label1 = Text("Formule connue :", font_size=36, color=BLUE)
        true_formula = MathTex(r"\sin(2x) = 2\sin(x)\cos(x)", font_size=42)
        label1.to_edge(UP)
        true_formula.next_to(label1, DOWN, buff=0.8)

        self.play(Write(label1), run_time=1.0)
        self.play(FadeIn(true_formula), run_time=1.5)
        self.wait(2.0)

        label2 = Text("Fausse generalisation :", font_size=36, color=RED)
        false_formula = MathTex(r"\sin(6x) \neq 6\sin(x)\cos(x)", font_size=42, color=RED)
        label2.next_to(true_formula, DOWN, buff=1.0)
        false_formula.next_to(label2, DOWN, buff=0.5)

        self.play(Write(label2), run_time=1.0)
        self.play(FadeIn(false_formula), run_time=1.5)
        self.wait(3.0)

        cross = Cross(false_formula, stroke_color=RED, stroke_width=6)
        self.play(Create(cross), run_time=1.0)
        self.wait(2.0)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=1.0)

        # ===== COUNTEREXAMPLE (22s) =====
        ce_title = Text("Contre-exemple : x = pi/6", font_size=40, color=ORANGE)
        ce_title.to_edge(UP)
        self.play(Write(ce_title), run_time=1.5)

        step1 = MathTex(
            r"\sin\!\left(6 \cdot \frac{\pi}{6}\right)",
            r"= \sin(\pi)",
            r"= 0",
            font_size=38
        )
        step1.next_to(ce_title, DOWN, buff=0.8)
        self.play(Write(step1), run_time=3.0)
        self.wait(2.0)

        step2 = MathTex(
            r"6\sin\frac{\pi}{6}\cos\frac{\pi}{6}",
            r"= 6 \cdot \frac{1}{2} \cdot \frac{\sqrt{3}}{2}",
            r"= \frac{3\sqrt{3}}{2}",
            font_size=38
        )
        step2.next_to(step1, DOWN, buff=0.8)
        self.play(Write(step2), run_time=3.0)
        self.wait(2.0)

        neq = MathTex(r"0 \neq \frac{3\sqrt{3}}{2}", font_size=48, color=RED)
        neq.next_to(step2, DOWN, buff=0.8)
        box = SurroundingRectangle(neq, color=RED, buff=0.2)
        self.play(Write(neq), Create(box), run_time=2.0)
        self.wait(3.0)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=1.0)

        # ===== CORRECT_RULE (30s) =====
        cr_title = Text("Regle correcte", font_size=44, color=GREEN)
        cr_title.to_edge(UP)
        self.play(Write(cr_title), run_time=1.5)

        step_a = MathTex(r"\sin(6x) = \sin(2 \cdot 3x)", font_size=42)
        step_a.next_to(cr_title, DOWN, buff=0.8)
        self.play(Write(step_a), run_time=2.0)
        self.wait(2.0)

        step_b = MathTex(r"= 2\sin(3x)\cos(3x)", font_size=42, color=GREEN)
        step_b.next_to(step_a, DOWN, buff=0.5)
        self.play(Write(step_b), run_time=2.0)
        self.wait(2.0)

        rule_box_content = VGroup(
            MathTex(r"\sin(2u) = 2\sin(u)\cos(u)", font_size=40),
            Text("avec  u = 3x", font_size=32, color=GREY_B)
        ).arrange(DOWN, buff=0.3)
        rule_box_content.next_to(step_b, DOWN, buff=1.0)
        rule_rect = SurroundingRectangle(rule_box_content, color=GREEN, buff=0.3, corner_radius=0.1)

        self.play(FadeIn(rule_box_content), Create(rule_rect), run_time=2.5)
        self.wait(5.0)

        remember = Text("A retenir !", font_size=52, color=YELLOW)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=1.0)
        self.play(FadeIn(remember), run_time=1.5)
        self.wait(3.0)
        self.play(FadeOut(remember), run_time=1.0)
'''

cell5_source = (
    '# ============================================================\n'
    '# CELL 5 — Manim code generation (LLM call)\n'
    '# ============================================================\n'
    '\n'
    '_MANIM_PROMPT_TEMPLATE = (\n'
    '    "Tu es un expert Manim (Community Edition). Genere un fichier Python complet scene.py\\n"\n'
    '    "contenant une classe MistakeVideo(Scene) qui produit une animation pedagogique.\\n"\n'
    '    "\\n"\n'
    '    "Voici le script JSON de la video :\\n"\n'
    '    "\\n"\n'
    '    "{script_json}\\n"\n'
    '    "\\n"\n'
    '    "CONTRAINTES STRICTES :\\n"\n'
    '    "1. Un seul fichier, une seule classe : MistakeVideo(Scene)\\n"\n'
    '    "2. Importer uniquement depuis manim : from manim import *\\n"\n'
    '    "3. Pour chaque segment, respecter le run_time ~ target_seconds\\n"\n'
    '    "4. Utiliser MathTex pour les formules LaTeX et Text() pour le texte francais\\n"\n'
    '    "5. TOUT le texte affiche doit etre en FRANCAIS\\n"\n'
    '    "6. Montrer clairement la formule incorrecte (en rouge), puis la corriger (en vert)\\n"\n'
    '    "7. Utiliser des animations simples : Write, FadeIn, FadeOut, Transform, Create\\n"\n'
    '    "8. Nettoyer l\'ecran entre les segments\\n"\n'
    '    "9. Ne pas utiliser de son, de voix, ni de fichier externe\\n"\n'
    '    "10. Le code doit etre executable avec : manim -qk scene.py MistakeVideo\\n"\n'
    '    "11. Utiliser self.wait() pour ajuster la duree\\n"\n'
    '    "12. Utiliser Text() (pas Tex()) pour le texte francais avec accents\\n"\n'
    '    "\\n"\n'
    '    "Reponds UNIQUEMENT avec le code Python, sans explication, sans markdown, sans ```.\\n"\n'
    ')\n'
    '\n'
    'MANIM_GENERATION_PROMPT = _MANIM_PROMPT_TEMPLATE.format(\n'
    '    script_json=json.dumps(script_data, ensure_ascii=False, indent=2)\n'
    ')\n'
    '\n'
    '\n'
    '# --------------- Mock Manim code ---------------\n'
    'MOCK_MANIM_CODE = ' + repr(mock_manim_code) + '\n'
    '\n'
    '\n'
    '# --------------- Generate or mock ---------------\n'
    'if LLM_AVAILABLE and not MOCK_MODE:\n'
    '    print("Appel du LLM pour generer le code Manim...")\n'
    '    raw_manim = call_llm(MANIM_GENERATION_PROMPT)\n'
    '    manim_code = raw_manim\n'
    '    if manim_code.startswith("```"):\n'
    '        lines = manim_code.split("\\n")\n'
    '        lines = [l for l in lines if not l.strip().startswith("```")]\n'
    '        manim_code = "\\n".join(lines)\n'
    '    print("Code Manim genere par le LLM.")\n'
    'else:\n'
    '    print("Mode MOCK : utilisation du code Manim integre.")\n'
    '    manim_code = MOCK_MANIM_CODE\n'
    '\n'
    'SCENE_PY.write_text(manim_code, encoding="utf-8")\n'
    'print(f"Code Manim sauvegarde dans {SCENE_PY}")\n'
    'print(f"Longueur : {len(manim_code)} caracteres")\n'
)
cells.append({
    "cell_type": "code",
    "execution_count": None,
    "metadata": {},
    "outputs": [],
    "source": cell5_source,
})

# ======================================================================
# CELL 6 — Render Manim video
# ======================================================================
code(
    '# ============================================================\n'
    '# CELL 6 — Render Manim video\n'
    '# ============================================================\n'
    'import glob as _glob\n'
    '\n'
    '# -qk = 4K quality; use -ql for quick/low-quality test renders\n'
    'MANIM_QUALITY = "-qk"\n'
    '\n'
    'manim_cmd = [\n'
    '    "manim", MANIM_QUALITY,\n'
    '    str(SCENE_PY), "MistakeVideo",\n'
    '    "-o", "video.mp4",\n'
    '    "--media_dir", str(OUTPUT_DIR / "media")\n'
    ']\n'
    '\n'
    'print(f"Commande Manim : {\' \'.join(manim_cmd)}")\n'
    'print("Rendu en cours (cela peut prendre quelques minutes)...")\n'
    '\n'
    'result = subprocess.run(\n'
    '    manim_cmd,\n'
    '    capture_output=True, text=True, timeout=600\n'
    ')\n'
    '\n'
    'if result.returncode != 0:\n'
    '    print("=== STDERR ===")\n'
    '    print(result.stderr[-2000:])\n'
    '    raise RuntimeError(f"Manim a echoue (code {result.returncode}).")\n'
    '\n'
    '# Manim outputs to a nested path; find the actual file\n'
    'candidates = _glob.glob(str(OUTPUT_DIR / "media" / "**" / "video.mp4"), recursive=True)\n'
    'if not candidates:\n'
    '    candidates = _glob.glob(str(OUTPUT_DIR / "media" / "**" / "*.mp4"), recursive=True)\n'
    '\n'
    'if candidates:\n'
    '    rendered_path = Path(candidates[0])\n'
    '    shutil.copy2(rendered_path, VIDEO_PATH)\n'
    '    print(f"Video rendue : {VIDEO_PATH} ({VIDEO_PATH.stat().st_size / 1e6:.1f} Mo)")\n'
    'else:\n'
    '    raise FileNotFoundError(\n'
    '        f"Aucun fichier MP4 trouve dans {OUTPUT_DIR / \'media\'}."\n'
    '    )\n'
)

# ======================================================================
# CELL 7 — Audio generation (Azure TTS)
# ======================================================================
code(
    '# ============================================================\n'
    '# CELL 7 — Audio generation (Azure TTS)\n'
    '# ============================================================\n'
    '\n'
    '# Concatenate all narrations in segment order\n'
    'full_narration = " ".join(\n'
    '    seg["narration"] for seg in script_data["segments"]\n'
    ')\n'
    'print(f"Narration complete ({len(full_narration)} caracteres) :")\n'
    'print(full_narration[:300] + "..." if len(full_narration) > 300 else full_narration)\n'
    'print()\n'
    '\n'
    '\n'
    'def generate_audio_azure(text: str, output_path: Path, voice: str = VOICE_NAME) -> Path:\n'
    '    """Generate speech audio using Azure Cognitive Services TTS."""\n'
    '    import azure.cognitiveservices.speech as speechsdk\n'
    '\n'
    '    speech_config = speechsdk.SpeechConfig(\n'
    '        subscription=AZURE_SPEECH_KEY,\n'
    '        region=AZURE_SPEECH_REGION\n'
    '    )\n'
    '    speech_config.speech_synthesis_voice_name = voice\n'
    '    speech_config.set_speech_synthesis_output_format(\n'
    '        speechsdk.SpeechSynthesisOutputFormat.Audio16Khz32KBitRateMonoMp3\n'
    '    )\n'
    '\n'
    '    audio_config = speechsdk.audio.AudioOutputConfig(filename=str(output_path))\n'
    '    synthesizer = speechsdk.SpeechSynthesizer(\n'
    '        speech_config=speech_config,\n'
    '        audio_config=audio_config\n'
    '    )\n'
    '\n'
    '    result = synthesizer.speak_text_async(text).get()\n'
    '\n'
    '    if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:\n'
    '        print(f"Audio genere : {output_path} ({output_path.stat().st_size / 1e3:.0f} Ko)")\n'
    '        return output_path\n'
    '    elif result.reason == speechsdk.ResultReason.Canceled:\n'
    '        details = result.cancellation_details\n'
    '        raise RuntimeError(\n'
    '            f"Azure TTS annule : {details.reason}\\n{details.error_details}"\n'
    '        )\n'
    '    else:\n'
    '        raise RuntimeError(f"Azure TTS resultat inattendu : {result.reason}")\n'
    '\n'
    '\n'
    'def generate_audio_mock(text: str, output_path: Path) -> Path:\n'
    '    """Generate a silent MP3 placeholder (mock mode)."""\n'
    '    duration_s = max(5, len(text) / 15)\n'
    '    print(f"Mode MOCK : generation d\'un audio silencieux de {duration_s:.0f}s")\n'
    '\n'
    '    if FFMPEG_AVAILABLE:\n'
    '        subprocess.run([\n'
    '            "ffmpeg", "-y",\n'
    '            "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",\n'
    '            "-t", str(int(duration_s)),\n'
    '            "-c:a", "libmp3lame", "-b:a", "32k",\n'
    '            str(output_path)\n'
    '        ], capture_output=True, check=True)\n'
    '    else:\n'
    '        import wave\n'
    '        import struct\n'
    '        wav_path = output_path.with_suffix(".wav")\n'
    '        n_frames = int(44100 * duration_s)\n'
    '        with wave.open(str(wav_path), "w") as wf:\n'
    '            wf.setnchannels(1)\n'
    '            wf.setsampwidth(2)\n'
    '            wf.setframerate(44100)\n'
    '            wf.writeframes(struct.pack(f"<{n_frames}h", *([0] * n_frames)))\n'
    '        print(f"(WAV silencieux cree : {wav_path})")\n'
    '        return wav_path\n'
    '\n'
    '    print(f"Audio mock : {output_path} ({output_path.stat().st_size / 1e3:.0f} Ko)")\n'
    '    return output_path\n'
    '\n'
    '\n'
    '# --------------- Generate or mock ---------------\n'
    'if AZURE_AVAILABLE:\n'
    '    audio_file = generate_audio_azure(full_narration, AUDIO_PATH)\n'
    'else:\n'
    '    print("Azure TTS non disponible.")\n'
    '    audio_file = generate_audio_mock(full_narration, AUDIO_PATH)\n'
    '\n'
    'print(f"\\nFichier audio final : {audio_file}")\n'
)

# ======================================================================
# CELL 8 — Merge video and audio
# ======================================================================
code(
    '# ============================================================\n'
    '# CELL 8 — Merge video and audio\n'
    '# ============================================================\n'
    '\n'
    'def merge_ffmpeg(video: Path, audio: Path, output: Path) -> Path:\n'
    '    """Merge video and audio using ffmpeg."""\n'
    '    cmd = [\n'
    '        "ffmpeg", "-y",\n'
    '        "-i", str(video),\n'
    '        "-i", str(audio),\n'
    '        "-c:v", "copy",\n'
    '        "-c:a", "aac",\n'
    '        "-shortest",\n'
    '        str(output)\n'
    '    ]\n'
    '    print(f"Commande : {\' \'.join(cmd)}")\n'
    '    result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)\n'
    '    if result.returncode != 0:\n'
    '        raise RuntimeError(f"ffmpeg a echoue :\\n{result.stderr[-1000:]}")\n'
    '    return output\n'
    '\n'
    '\n'
    'def merge_moviepy(video: Path, audio: Path, output: Path) -> Path:\n'
    '    """Fallback merge using moviepy."""\n'
    '    from moviepy.editor import VideoFileClip, AudioFileClip\n'
    '\n'
    '    print("Utilisation de moviepy comme alternative a ffmpeg...")\n'
    '    video_clip = VideoFileClip(str(video))\n'
    '    audio_clip = AudioFileClip(str(audio))\n'
    '\n'
    '    duration = min(video_clip.duration, audio_clip.duration)\n'
    '    final = video_clip.subclip(0, duration).set_audio(\n'
    '        audio_clip.subclip(0, duration)\n'
    '    )\n'
    '    final.write_videofile(\n'
    '        str(output),\n'
    '        codec="libx264",\n'
    '        audio_codec="aac",\n'
    '        logger=None\n'
    '    )\n'
    '    video_clip.close()\n'
    '    audio_clip.close()\n'
    '    return output\n'
    '\n'
    '\n'
    '# --------------- Merge ---------------\n'
    'if not VIDEO_PATH.exists():\n'
    '    raise FileNotFoundError(f"Video introuvable : {VIDEO_PATH}")\n'
    'if not audio_file.exists():\n'
    '    raise FileNotFoundError(f"Audio introuvable : {audio_file}")\n'
    '\n'
    'print(f"Fusion de :\\n  Video : {VIDEO_PATH}\\n  Audio : {audio_file}")\n'
    '\n'
    'if FFMPEG_AVAILABLE:\n'
    '    merge_ffmpeg(VIDEO_PATH, audio_file, FINAL_PATH)\n'
    'else:\n'
    '    try:\n'
    '        merge_moviepy(VIDEO_PATH, audio_file, FINAL_PATH)\n'
    '    except ImportError:\n'
    '        print("ERREUR : ni ffmpeg ni moviepy ne sont disponibles.")\n'
    '        print("Installez ffmpeg ou moviepy : pip install moviepy")\n'
    '        shutil.copy2(VIDEO_PATH, FINAL_PATH)\n'
    '        print(f"Copie de la video sans audio vers {FINAL_PATH}")\n'
    '\n'
    'print(f"\\nFichier final : {FINAL_PATH}")\n'
)

# ======================================================================
# CELL 9 — Final diagnostics
# ======================================================================
code(
    '# ============================================================\n'
    '# CELL 9 — Final diagnostics\n'
    '# ============================================================\n'
    '\n'
    'print("=" * 60)\n'
    'print("DIAGNOSTIC FINAL")\n'
    'print("=" * 60)\n'
    '\n'
    'for label, path in [\n'
    '    ("Script JSON", SCRIPT_JSON_PATH),\n'
    '    ("Code Manim", SCENE_PY),\n'
    '    ("Video brute", VIDEO_PATH),\n'
    '    ("Audio", audio_file),\n'
    '    ("Video finale", FINAL_PATH),\n'
    ']:\n'
    '    if path.exists():\n'
    '        size = path.stat().st_size\n'
    '        unit = "Mo" if size > 1e6 else "Ko"\n'
    '        val = size / 1e6 if size > 1e6 else size / 1e3\n'
    '        print(f"  OK {label:16s} : {path}  ({val:.1f} {unit})")\n'
    '    else:\n'
    '        print(f"  XX {label:16s} : MANQUANT -- {path}")\n'
    '\n'
    '# Duration check via ffprobe\n'
    'if FINAL_PATH.exists() and FFMPEG_AVAILABLE:\n'
    '    try:\n'
    '        probe = subprocess.run(\n'
    '            ["ffprobe", "-v", "quiet", "-show_entries", "format=duration",\n'
    '             "-of", "csv=p=0", str(FINAL_PATH)],\n'
    '            capture_output=True, text=True, timeout=10\n'
    '        )\n'
    '        duration = float(probe.stdout.strip())\n'
    '        print(f"\\n  Duree finale : {duration:.1f}s ({duration/60:.1f} min)")\n'
    '    except Exception as e:\n'
    '        print(f"\\n  (Impossible de lire la duree : {e})")\n'
    '\n'
    'print()\n'
    'if FINAL_PATH.exists():\n'
    '    print("Pipeline termine avec succes.")\n'
    '    print(f"Fichier de sortie : {FINAL_PATH}")\n'
    'else:\n'
    '    print("ATTENTION : le fichier final n\'a pas ete produit.")\n'
    '\n'
    'if MOCK_MODE:\n'
    '    print("\\nNote : execution en MODE MOCK (LLM et/ou Azure TTS indisponibles).")\n'
    '    print("Pour une execution complete, configurez :")\n'
    '    if not LLM_AVAILABLE:\n'
    '        print(f"  - Installez le CLI \'{LLM_CLI}\'")\n'
    '    if not AZURE_AVAILABLE:\n'
    '        print("  - Definissez AZURE_SPEECH_KEY et AZURE_SPEECH_REGION")\n'
)


# ======================================================================
# Assemble and write notebook
# ======================================================================
notebook = {
    "cells": cells,
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3"
        },
        "language_info": {
            "name": "python",
            "version": "3.11.0"
        }
    },
    "nbformat": 4,
    "nbformat_minor": 4,
}

out_path = Path(__file__).parent / "pipeline.ipynb"
out_path.write_text(json.dumps(notebook, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"Notebook written to {out_path}")
print(f"Total cells: {len(cells)}")
