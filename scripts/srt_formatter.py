import os
import sys

def format_timestamp(seconds):
    """Convert seconds to SRT timestamp format HH:MM:SS,mmm"""
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    msecs = int((seconds % 1) * 1000)
    return f"{hrs:02}:{mins:02}:{secs:02},{msecs:03}"

def create_srt(entries, output_path):
    """
    entries: List of tuples (start_time, end_time, text)
    """
    with open(output_path, 'w', encoding='utf-8') as f:
        for i, (start, end, text) in enumerate(entries, 1):
            f.write(f"{i}\n")
            f.write(f"{format_timestamp(start)} --> {format_timestamp(end)}\n")
            f.write(f"{text}\n\n")

if __name__ == "__main__":
    # Simple CLI to allow the agent to pipe data into the formatter
    if len(sys.argv) < 3:
        print("Usage: python srt_formatter.py <output_path> <entries_json>")
        sys.exit(1)
    
    import json
    output_path = sys.argv[1]
    try:
        entries = json.loads(sys.argv[2])
        create_srt(entries, output_path)
        print(f"Successfully wrote SRT to {output_path}")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
