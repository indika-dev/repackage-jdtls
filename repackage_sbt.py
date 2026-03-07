import re
import requests
from urllib.parse import urljoin
import zipfile
import os
from os import listdir
from os.path import isfile, join
import tempfile
import json
from shutil import copyfile 

base_url = 'https://open-vsx.org/api/VMware/vscode-spring-boot'

def get_latest_version():
    milestones_res = requests.get(base_url, allow_redirects=True)
    if(milestones_res.status_code != 200):
        raise Exception('call to OpenVSX API failed')
    return (json.loads(milestones_res.text))['version']

def get_sbt_download_url(version):
    pkg_name_res = requests.get(base_url, allow_redirects=True)
    if(pkg_name_res.status_code != 200):
        raise Exception('call to OpenVSX API failed')
    milestones_parsed = json.loads(pkg_name_res.text)
    return milestones_parsed['downloads']['universal']

def get_sbt_launcher_name(mypath):
    ls_dir=join(mypath, 'extension/language-server')
    onlyfiles = [f for f in listdir(ls_dir) if isfile(join(ls_dir, f))]
    if len(onlyfiles) < 1:
        raise Exception('Could not find the SBT  launcher plugin')

    if len(onlyfiles) > 1:
        raise Exception('Found more than one SBT launcher plugin')

    return join(ls_dir, onlyfiles[0])

def download_file(url):
    with tempfile.TemporaryDirectory() as tmp:
        res = requests.get(url)
        file_path = urljoin(tmp, 'sbt.zip')
        with open(file_path, 'wb') as file:
            file.write(res.content)
        return file_path

def extract_zip(tar_gz_path):
    with zipfile.ZipFile(tar_gz_path, "r:zip") as unzip:
        with tempfile.TemporaryDirectory() as tmp:
            ex_dir = f'{tmp}/sbt'
            unzip.extractall(path=ex_dir)
            # creating a hard link instead of moving the file
            # https://github.com/nvim-java/release-jdtls/issues/1
            os.link(get_sbt_launcher_name(ex_dir), f'{ex_dir}/extension/language-server/spring-boot-language-server.jar')
            # move(f'{ex_dir}/plugins/{equinox_plugin_path}', f'{ex_dir}/plugins/org.eclipse.equinox.launcher.jar')
            with tempfile.TemporaryDirectory() as tmpout:
                out_path = f'{tmpout}/sbt.zip'
                with zipfile.open(out_path, "w:zip") as zipout:
                    for file in os.listdir(ex_dir):
                        zipout.add(f'{ex_dir}/{file}',arcname=file, recursive=True)
                copyfile(f'{tmpout}/sbt.zip', './VMware.vscode-spring-boot.vsix')

if os.environ.get('SBT_VERSION'):
    is_custom_version = True
    version = os.environ.get('SBT_VERSION')
else:
    is_custom_version = False
    version = get_latest_version()

print(f"re-packaging version {version}")

download_url = get_sbt_download_url(version)
downloaded_path = download_file(download_url)
extract_zip(downloaded_path)
