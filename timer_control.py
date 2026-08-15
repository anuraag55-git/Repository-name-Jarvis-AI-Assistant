import threading
import time


# ============================================================
# TIMER STORAGE
# ============================================================

active_timers = []


# ============================================================
# TIMER WORKER
# ============================================================

def _timer_worker(seconds, label):

    time.sleep(seconds)

    print()
    print("=" * 60)
    print("[TIMER FINISHED]")
    print(label)
    print("=" * 60)
    print()

    try:
        import winsound

        for _ in range(3):

            winsound.Beep(
                1000,
                500
            )

            time.sleep(0.2)

    except Exception as e:

        print(
            "Alarm sound error:",
            e
        )


# ============================================================
# START TIMER
# ============================================================

def start_timer(seconds, label="Timer"):

    try:

        seconds = float(seconds)

        if seconds <= 0:

            return "The timer must be greater than zero."

        thread = threading.Thread(
            target=_timer_worker,
            args=(seconds, label),
            daemon=True
        )

        thread.start()

        active_timers.append({
            "thread": thread,
            "seconds": seconds,
            "label": label,
            "started": time.time()
        })

        if seconds < 60:

            duration = f"{int(seconds)} seconds"

        elif seconds < 3600:

            minutes = int(seconds // 60)

            duration = f"{minutes} minutes"

        else:

            hours = int(seconds // 3600)

            minutes = int(
                (seconds % 3600) // 60
            )

            if minutes:

                duration = (
                    f"{hours} hours "
                    f"and {minutes} minutes"
                )

            else:

                duration = f"{hours} hours"

        return (
            f"Timer set for {duration}."
        )

    except Exception as e:

        print(
            "Timer Error:",
            e
        )

        return "I couldn't set the timer."


# ============================================================
# CANCEL ALL TIMERS
# ============================================================

def cancel_timers():

    active_timers.clear()

    return "All timers cancelled."