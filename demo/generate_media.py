#!/usr/bin/env python3
"""Build an original, fully local Jellyfin catalogue for theme previews."""

from __future__ import annotations

from html import escape
import math
from pathlib import Path
import shutil
import struct
import subprocess
import wave
import xml.etree.ElementTree as ET

ROOT = Path(__file__).parent / "media"
RATE = 22050

FILMS = [
    ("Les jardins de verre", 2024, "Drame, Science-fiction", "Dans une serre bâtie au bord d'une ville noyée de brume, une botaniste découvre des plantes qui gardent la mémoire des lieux.", "18364a", "72c4b8"),
    ("La dernière lumière de Bellune", 2023, "Drame, Mystère", "Une restauratrice revient sur l'île de son enfance pour rallumer le phare fermé depuis vingt ans.", "553b51", "eeae79"),
    ("Cartes pour un ciel absent", 2025, "Aventure, Drame", "Deux sœurs suivent les cartes inachevées de leur grand-père à travers les plateaux du sud.", "1d5365", "edc76a"),
    ("Le train des jours calmes", 2022, "Comédie, Drame", "À bord d'un train régional, des voyageurs ordinaires s'entraident pendant une longue panne d'hiver.", "31536b", "e9a978"),
    ("Les voix sous la neige", 2024, "Mystère, Thriller", "Une opératrice radio isolée reçoit chaque nuit un bulletin météo daté du lendemain.", "253c5c", "9bd6d3"),
    ("Un été couleur d'orage", 2021, "Romance, Drame", "Au bord d'un lac de montagne, une photographe et un musicien retapent le vieux cinéma du village.", "9a5945", "f0c37a"),
    ("La cité des lucioles", 2025, "Aventure, Fantastique", "Une apprentie cartographe cherche le quartier disparu qui n'apparaît qu'à la tombée du jour.", "293d59", "f0ce67"),
    ("Les heures entre deux ports", 2023, "Drame, Voyage", "Un capitaine à la retraite entreprend un dernier trajet pour remettre une boîte à son destinataire.", "205568", "85c9c4"),
]

SERIES = [
    {
        "title": "Les Archives du Nord", "year": 2024, "genre": "Mystère, Drame",
        "plot": "Dans une petite ville portuaire, trois archivistes relient des documents oubliés à des histoires encore vivantes.",
        "colors": ("24394e", "d8ad67"),
        "episodes": [
            ("La boîte 17", "Une boîte sans étiquette arrive aux archives avec une clé qui ouvre une salle murée."),
            ("L'encre bleue", "Une lettre réécrite à l'encre bleue contredit le récit officiel d'une vieille tempête."),
            ("Le plan du quai", "Un plan cadastral révèle une rue absente de toutes les cartes récentes."),
        ],
    },
    {
        "title": "L'Atelier des marées", "year": 2023, "genre": "Comédie, Drame",
        "plot": "Une équipe de voisins transforme un ancien chantier naval en atelier de réparation et en maison commune.",
        "colors": ("245965", "e9b86d"),
        "episodes": [
            ("La barque rouge", "Le premier chantier de l'équipe est une barque que personne n'ose jeter."),
            ("Le mur du fond", "La rénovation révèle une fresque peinte par les anciens du quartier."),
            ("Jour de grande marée", "La fête d'ouverture est menacée par une marée plus haute que prévu."),
        ],
    },
    {
        "title": "Météores de poche", "year": 2025, "genre": "Science-fiction, Aventure",
        "plot": "Dans un observatoire itinérant, une jeune équipe suit de minuscules signaux venus des confins du système solaire.",
        "colors": ("232f60", "a9b5ed"),
        "episodes": [
            ("Une minute de silence", "Un signal bref revient exactement à la même heure trois nuits de suite."),
            ("Le petit point vert", "Une donnée oubliée conduit l'équipe vers un astéroïde inattendu."),
            ("La nuit des trajectoires", "Le groupe doit choisir entre corriger une orbite et préserver son observation."),
        ],
    },
]

ALBUMS = [
    {
        "artist": "Mina Orme", "album": "Cartographie de la pluie", "year": 2024,
        "genre": "Électronique douce", "root": 110, "bpm": 84, "colors": ("244a5c", "9bd0c5"),
        "tracks": ["Les toits mouillés", "Fenêtre ouverte", "Rivière dans la ville", "Après l'averse", "Lumière sur l'asphalte"],
    },
    {
        "artist": "Les Verres Noirs", "album": "L'heure bleue", "year": 2023,
        "genre": "Indie, Pop", "root": 123, "bpm": 96, "colors": ("493b60", "d5a5d2"),
        "tracks": ["Un autre dimanche", "Les chambres hautes", "L'heure bleue", "Sans faire de bruit", "À l'ouest"],
    },
    {
        "artist": "Noé Sylve", "album": "Jours de travers", "year": 2025,
        "genre": "Folk, Ambient", "root": 98, "bpm": 78, "colors": ("596348", "dbc888"),
        "tracks": ["Le sentier court", "Jours de travers", "L'ombre du figuier", "Ce que garde le vent", "Au bord du champ"],
    },
    {
        "artist": "Atelier Lointain", "album": "Les lampes du quai", "year": 2022,
        "genre": "Jazz, Instrumental", "root": 131, "bpm": 108, "colors": ("1e5260", "e7a96d"),
        "tracks": ["Dernier bateau", "Les lampes du quai", "Café des marins", "Trois coups de cloche", "Marée basse"],
    },
    {
        "artist": "Sacha Lune", "album": "Aube sur la ligne six", "year": 2024,
        "genre": "Piano, Cinématique", "root": 104, "bpm": 88, "colors": ("5a4655", "efc57d"),
        "tracks": ["Premier départ", "Les vitres s'éclairent", "Aube sur la ligne six", "Correspondance", "La ville respire"],
    },
]


def write_nfo(path: Path, kind: str, values: dict[str, object]) -> None:
    root = ET.Element(kind)
    for key, value in values.items():
        if key == "track" and isinstance(value, list):
            for position, title in value:
                track = ET.SubElement(root, "track")
                ET.SubElement(track, "position").text = str(position)
                ET.SubElement(track, "title").text = str(title)
            continue
        if isinstance(value, list):
            for entry in value:
                ET.SubElement(root, key).text = str(entry)
        else:
            ET.SubElement(root, key).text = str(value)
    path.write_bytes(ET.tostring(root, encoding="utf-8", xml_declaration=True))


def wrapped_title(title: str, width: int = 19) -> list[str]:
    words = title.split()
    lines: list[str] = []
    current = ""
    for word in words:
        if current and len(current) + len(word) + 1 > width:
            lines.append(current)
            current = word
        else:
            current = f"{current} {word}".strip()
    if current:
        lines.append(current)
    return lines[:4]


def make_cover(path: Path, title: str, subtitle: str, colors: tuple[str, str], square: bool = False, landscape: bool = False) -> None:
    width, height = (1280, 720) if landscape else (720, 720) if square else (640, 960)
    first, second = colors
    title_lines = wrapped_title(title, 23 if square else 20)
    title_y = height - (160 if square else 220)
    title_svg = "".join(
        f'<text x="{width // 2}" y="{title_y + index * 54}" text-anchor="middle" class="title">{escape(line)}</text>'
        for index, line in enumerate(title_lines)
    )
    art = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
    <defs>
      <linearGradient id="sky" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#{first}"/><stop offset="1" stop-color="#{second}"/></linearGradient>
      <linearGradient id="veil" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#07131c" stop-opacity="0"/><stop offset="1" stop-color="#07131c" stop-opacity=".9"/></linearGradient>
      <filter id="blur"><feGaussianBlur stdDeviation="34"/></filter>
    </defs>
    <rect width="100%" height="100%" fill="url(#sky)"/>
    <circle cx="{width * .68:.0f}" cy="{height * .32:.0f}" r="{width * .18:.0f}" fill="#{second}" opacity=".55" filter="url(#blur)"/>
    <path d="M0 {height*.68:.0f} Q{width*.22:.0f} {height*.51:.0f} {width*.45:.0f} {height*.7:.0f} T{width} {height*.62:.0f} V{height} H0Z" fill="#07131c" opacity=".34"/>
    <path d="M0 {height*.78:.0f} Q{width*.27:.0f} {height*.65:.0f} {width*.49:.0f} {height*.8:.0f} T{width} {height*.73:.0f} V{height} H0Z" fill="#07131c" opacity=".44"/>
    <path d="M{width*.1:.0f} {height*.6:.0f} Q{width*.45:.0f} {height*.35:.0f} {width*.9:.0f} {height*.59:.0f}" fill="none" stroke="#ffffff" stroke-opacity=".42" stroke-width="2"/>
    <rect width="100%" height="100%" fill="url(#veil)"/>
    <text x="{width//2}" y="{75 if square else 95}" text-anchor="middle" class="tag">{escape(subtitle.upper())}</text>
    {title_svg}
    <text x="{width//2}" y="{height-42}" text-anchor="middle" class="foot">ÉDITION DÉMO · CRÉATION FICTIVE</text>
    <style>.tag{{font:600 16px 'DejaVu Sans',sans-serif;letter-spacing:4px;fill:#fff;opacity:.82}}.title{{font:700 42px 'DejaVu Sans',sans-serif;fill:#fff}}.foot{{font:500 11px 'DejaVu Sans',sans-serif;letter-spacing:2px;fill:#fff;opacity:.72}}</style>
    </svg>'''
    path.parent.mkdir(parents=True, exist_ok=True)
    svg_path = path.with_suffix(".svg")
    svg_path.write_text(art, encoding="utf-8")
    subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "svg_pipe", "-i", str(svg_path), "-frames:v", "1", "-q:v", "3", str(path)],
        check=True,
    )
    svg_path.unlink()


def make_video(path: Path, colors: tuple[str, str]) -> None:
    background, accent = colors
    path.parent.mkdir(parents=True, exist_ok=True)
    source = f"color=c=0x{background}:s=640x360:r=15:d=12"
    video_filter = (
        f"drawbox=x='30+110*sin(t*0.55)':y='36+30*cos(t*0.7)':w=250:h=270:color=0x{accent}@0.28:t=fill,"
        "drawbox=x='360-90*sin(t*0.4)':y='72+24*sin(t*0.65)':w=190:h=220:color=white@0.08:t=fill"
    )
    subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i", source,
         "-vf", video_filter, "-an", "-c:v", "mpeg4", "-q:v", "8", "-pix_fmt", "yuv420p", str(path)],
        check=True,
    )


def make_track(path: Path, root_hz: float, bpm: int, track_index: int, album_index: int) -> None:
    """Render a brief original chord-and-arpeggio test track as stereo PCM."""
    seconds = 12
    total = RATE * seconds
    beat = 60.0 / bpm
    bar = beat * 4
    progressions = [0, 5, 3, 7] if album_index % 2 == 0 else [0, 3, 5, 4]
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as out:
        out.setnchannels(2)
        out.setsampwidth(2)
        out.setframerate(RATE)
        frames = bytearray()
        for frame in range(total):
            t = frame / RATE
            chord = progressions[min(3, int(t / bar))]
            base = root_hz * (2 ** (chord / 12))
            arp_slot = int(t / (beat / 2)) % 3
            arp = base * (2 ** ([0, 4, 7][arp_slot] / 12))
            melody_pattern = [12, 7, 9, 7, 4, 2, 4, 7]
            melody_note = melody_pattern[(int(t / (beat / 2)) + track_index * 2) % len(melody_pattern)]
            melody = base * 2 * (2 ** (melody_note / 12))
            bass_phase = t % beat
            fade = min(1.0, t / 0.3, (seconds - t) / 0.6)
            pad = (math.sin(2 * math.pi * base * t) + math.sin(2 * math.pi * base * 1.5 * t) + math.sin(2 * math.pi * base * 1.25 * t)) / 3
            pluck = math.sin(2 * math.pi * arp * t) * math.exp(-((t % (beat / 2)) * 3.2))
            lead = math.sin(2 * math.pi * melody * t) * 0.25
            kick = math.sin(2 * math.pi * (55 - 20 * bass_phase / beat) * bass_phase) * math.exp(-bass_phase * 10) * 0.24
            left = int(14500 * fade * (0.32 * pad + 0.36 * pluck + 0.19 * lead + 0.22 * kick))
            right = int(14500 * fade * (0.32 * pad + 0.32 * pluck + 0.23 * lead + 0.22 * kick))
            frames.extend(struct.pack("<hh", left, right))
        out.writeframes(frames)


def add_movie(index: int, data: tuple[str, int, str, str, str]) -> None:
    title, year, genre, plot, bg, accent = data
    folder_name = f"{title} ({year})"
    folder = ROOT / "Films" / folder_name
    make_video(folder / f"{folder_name}.mp4", (bg, accent))
    make_cover(folder / "poster.jpg", title, f"Film · {year}", (bg, accent))
    make_cover(folder / "fanart.jpg", title, "Une histoire originale", (accent, bg), landscape=True)
    write_nfo(folder / "movie.nfo", "movie", {
        "title": title, "originaltitle": title, "year": year, "plot": plot,
        "genre": [g.strip() for g in genre.split(",")], "runtime": 12,
        "studio": "Cinéma des Marées", "country": "France", "tag": ["Démo", "Titre fictif"],
    })


def add_series(index: int, data: dict[str, object]) -> None:
    title = str(data["title"])
    year = int(data["year"])
    genre = str(data["genre"])
    plot = str(data["plot"])
    colors = data["colors"]
    folder_name = f"{title} ({year})"
    folder = ROOT / "Series" / folder_name
    make_cover(folder / "poster.jpg", title, f"Série · {year}", colors)
    make_cover(folder / "fanart.jpg", title, "Une série originale", (colors[1], colors[0]), landscape=True)
    write_nfo(folder / "tvshow.nfo", "tvshow", {
        "title": title, "originaltitle": title, "year": year, "plot": plot,
        "genre": [g.strip() for g in genre.split(",")], "studio": "Atelier Télévision", "tag": ["Démo", "Série fictive"],
    })
    season = folder / "Season 01"
    season.mkdir(parents=True, exist_ok=True)
    write_nfo(season / "season.nfo", "season", {"title": "Saison 1", "seasonnumber": 1})
    for number, (episode, episode_plot) in enumerate(data["episodes"], 1):
        episode_folder = season / f"{title} S01E{number:02d} - {episode}.mp4"
        make_video(episode_folder, colors)
        write_nfo(episode_folder.with_suffix(".nfo"), "episodedetails", {
            "title": episode, "showtitle": title, "season": 1, "episode": number,
            "year": year, "plot": episode_plot, "runtime": 12,
        })


def add_album(index: int, data: dict[str, object]) -> None:
    artist = str(data["artist"])
    album = str(data["album"])
    year = int(data["year"])
    colors = data["colors"]
    folder = ROOT / "Musique" / artist / f"{album} ({year})"
    make_cover(folder / "cover.jpg", album, f"{artist} · {year}", colors, square=True)
    for name in ("folder.jpg", "poster.jpg"):
        shutil.copyfile(folder / "cover.jpg", folder / name)
    artist_dir = folder.parent
    if not (artist_dir / "artist.nfo").exists():
        write_nfo(artist_dir / "artist.nfo", "artist", {
            "name": artist, "formed": int(data["year"]) - 4,
            "genre": str(data["genre"]), "biography": f"{artist} est un projet fictif créé pour cette médiathèque de démonstration.",
        })
    write_nfo(folder / "album.nfo", "album", {
        "title": album, "artist": artist, "albumartist": artist, "year": year,
        "genre": str(data["genre"]), "plot": f"{album}, un album fictif de {artist}, paru en {year}.",
        "track": list(enumerate(data["tracks"], 1)),
    })
    for position, title in enumerate(data["tracks"], 1):
        make_track(folder / f"{position:02d} - {title}.wav", float(data["root"]), int(data["bpm"]), position, index)


def main() -> None:
    marker = ROOT / ".jellyfin-theme-demo"
    if marker.exists():
        for child in ROOT.iterdir():
            if child == marker:
                continue
            if child.is_dir():
                shutil.rmtree(child)
            else:
                child.unlink()
    ROOT.mkdir(parents=True, exist_ok=True)
    marker.write_text("Generated by demo/generate_media.py\n", encoding="utf-8")
    if not shutil.which("ffmpeg"):
        raise SystemExit("FFmpeg est nécessaire pour créer les vidéos et les affiches.")
    for index, film in enumerate(FILMS):
        add_movie(index, film)
    for index, series in enumerate(SERIES):
        add_series(index, series)
    for index, album in enumerate(ALBUMS):
        add_album(index, album)
    print(f"Catalogue fictif généré dans {ROOT}")
    print(f"{len(FILMS)} films, {len(SERIES)} séries, {sum(len(s['episodes']) for s in SERIES)} épisodes, {len(ALBUMS)} albums et {sum(len(a['tracks']) for a in ALBUMS)} pistes")


if __name__ == "__main__":
    main()
