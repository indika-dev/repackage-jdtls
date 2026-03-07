import re
import requests
import json

base_url = 'https://open-vsx.org/api/VMware/vscode-spring-boot'

def get_latest_version():
    milestones_res = requests.get(base_url, allow_redirects=True)
    if(milestones_res.status_code != 200):
        raise Exception('call to OpenVSX API failed')
    return (json.loads(milestones_res.text))['version']
version = get_latest_version()
print(version)
