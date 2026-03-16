def format_time(seconds):

    ms = int(seconds * 1000)

    hours = ms // 3600000
    ms %= 3600000

    minutes = ms // 60000
    ms %= 60000

    seconds = ms // 1000
    ms %= 1000

    return f"{hours:02}:{minutes:02}:{seconds:02},{ms:03}"