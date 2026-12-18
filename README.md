# gsm-mcc-mnc
GSM MCC MNC List + Script

## command
```bash
tshark -i lo -l -f "udp port 4729" -Y "e212.imsi"   -T fields -e frame.number -e e212.imsi   -e e212.mcc -e e212.mnc -E separator=, | python3 -u enrich_imsi.py mcc-mnc-list.json
```
