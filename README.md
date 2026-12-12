# WizardScan FINAL - PRIVATE

## Delay Logic - VIEWS ke liye
acc1 = 0.2s, acc2 = 0.3s, acc3 = 0.4s, acc4 = 0.5s, acc5 = 0.6s ...
Har account alag time pe kholega, Telegram ko real lagega.

## Files
- main.py - 200 tak, view + delay ke saath
- accounts.json - 20 ka template, 200 tak badhao
- wizardscan.service - Contabo pe hamesha ON

## Contabo
sudo apt update && sudo apt install python3 python3-pip git -y
git clone <private-repo>
cd wizardscan
pip3 install -r requirements.txt
python3 main.py

## Systemd
sudo cp wizardscan.service /etc/systemd/system/
sudo systemctl daemon-reload && sudo systemctl enable wizardscan && sudo systemctl start wizardscan
