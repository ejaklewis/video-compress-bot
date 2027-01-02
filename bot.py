def compress_video(input_path, output_path):
    cmd = [
        "ffmpeg", "-y", "-i", input_path,
        "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,fps=30",
        "-c:v", "libx264",
        "-preset", "ultrafast",   # <-- ni paling penting, jimat RAM
        "-threads", "1",          # <-- jangan bagi dia bedal RAM
        "-b:v", "4M",
        "-maxrate", "5M",
        "-bufsize", "10M",
        "-c:a", "aac",
        "-b:a", "128k",
        "-movflags", "+faststart",
        output_path
    ]
    subprocess.run(cmd, check=True)
    return output_path
