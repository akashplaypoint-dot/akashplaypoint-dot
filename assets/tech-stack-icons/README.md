# Technology icon animation

`tech-stack.gif` is the transparent, looping 3D-style icon animation embedded in the profile README. `create_animation.py` regenerates it from the local SVG files; install the packages in `requirements.txt` and run:

```bash
python -m pip install -r assets/tech-stack-icons/requirements.txt
python assets/tech-stack-icons/create_animation.py
```

## Logo sources and use

The 12 marks in `source/simple-icons/` (JavaScript, TypeScript, Python, HTML5, CSS3, React, Android, Telegram, SQLite, Firebase, GitHub, and Gradle) were downloaded from the Simple Icons CDN. Its repository license and legal disclaimer are included alongside the SVGs. Simple Icons notes that its collection is released under CC0 but that individual icon licenses can vary; consult the included disclaimer and each brand's current licensing/guidelines before reuse.

The Java mark in `source/devicon/java.svg` is from [Devicon](https://github.com/devicons/devicon), under the included MIT license. The original reference SVGs in `source/` were collected from [SuperTinyIcons](https://github.com/edent/supertinyicons) and are retained as source references; the generated GIF uses the Simple Icons and Devicon files above.

The SVG brand marks are used to identify technologies. Names, logos, and trademarks remain the property of their respective owners. Inclusion does not imply endorsement; follow each brand's policies.