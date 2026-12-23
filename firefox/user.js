// MacBook8,1 (Intel HD 5300): sprzetowo dekoduje H.264, ale nie VP9 ani AV1.
// Wylaczone, zeby YouTube wysylal H.264 (do 1080p) zamiast obciazac procesor.
user_pref("media.av1.enabled", false);
user_pref("media.mediasource.vp9.enabled", false);
