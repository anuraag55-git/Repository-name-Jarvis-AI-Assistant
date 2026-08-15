from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL



def get_volume():

    devices = AudioUtilities.GetSpeakers()

    interface = devices.EndpointVolume

    volume = cast(
        interface,
        POINTER(IAudioEndpointVolume)
    )

    return volume




def increase_volume():

    volume = get_volume()

    current = volume.GetMasterVolumeLevelScalar()

    new_volume = min(
        current + 0.1,
        1.0
    )

    volume.SetMasterVolumeLevelScalar(
        new_volume,
        None
    )

    return "Volume increased"




def decrease_volume():

    volume = get_volume()

    current = volume.GetMasterVolumeLevelScalar()

    new_volume = max(
        current - 0.1,
        0.0
    )

    volume.SetMasterVolumeLevelScalar(
        new_volume,
        None
    )

    return "Volume decreased"




def set_volume(level):

    volume = get_volume()

    level = int(level)

    volume.SetMasterVolumeLevelScalar(
        level / 100,
        None
    )

    return f"Volume set to {level}%"




def mute():

    volume = get_volume()

    volume.SetMute(
        1,
        None
    )

    return "Muted"




def unmute():

    volume = get_volume()

    volume.SetMute(
        0,
        None
    )

    return "Unmuted"