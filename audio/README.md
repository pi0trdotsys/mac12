# Glosniki MacBook8,1: poprawki do thomas-shirley/macbook8.1-speaker-driver (fe54ad1)

Sterownik: /opt/macbook81-speaker (DKMS). Wycofanie: `sudo bash /opt/macbook81-speaker/install.sh -r`.

## Powrot na glosniki po odlaczeniu sluchawek (bez sudo)
    cp /opt/macbook81-speaker/mb81-jack-switch.sh /tmp/mb81-jack-switch
    patch /tmp/mb81-jack-switch audio/mb81-jack-switch.patch
    install -D -m 755 /tmp/mb81-jack-switch ~/.local/bin/mb81-jack-switch
    install -D -m 644 audio/mb81-jack-switch.override.conf ~/.config/systemd/user/mb81-jack-switch.service.d/override.conf
    systemctl --user daemon-reload && systemctl --user restart mb81-jack-switch

## Naprawa dzwieku po wybudzeniu (Fedora, alsa-state)
    sudo install -D -m 644 audio/mb81-resume-recover.override.conf /etc/systemd/system/mb81-resume-recover.service.d/override.conf
    sudo systemctl daemon-reload
