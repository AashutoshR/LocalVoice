"""Download and verify the published Spanish data and experiment backup."""

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil
import urllib.request
from zipfile import ZipFile


RELEASE = 'https://github.com/AashutoshR/LocalVoice/releases/download/assets-2026-12-10'


def checksum(path):
    with path.open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def download(url, path):
    temporary = path.with_suffix(path.suffix + '.part')
    request = urllib.request.Request(url, headers={'User-Agent': 'LocalVoice-restore'})
    with urllib.request.urlopen(request, timeout=120) as source, temporary.open('wb') as target:
        shutil.copyfileobj(source, target, length=1024 * 1024)
    temporary.replace(path)


def restore(destination):
    destination.mkdir(parents=True, exist_ok=True)
    destination = destination.resolve()
    cache = destination / '.asset-downloads'
    cache.mkdir(exist_ok=True)
    manifest_path = cache / 'assets-manifest.json'
    download(f'{RELEASE}/assets-manifest.json', manifest_path)
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    assert manifest['repository'] == 'AashutoshR/LocalVoice' and manifest['format'] == 1
    for number, entry in enumerate(manifest['archives'], 1):
        name = entry['name']
        if PurePosixPath(name).name != name or not name.endswith('.zip'):
            raise ValueError(f'Invalid archive name {name!r}')
        archive_path = cache / name
        if not archive_path.exists() or checksum(archive_path) != entry['sha256']:
            print(f"Downloading {number}/{len(manifest['archives'])}: {name}", flush=True)
            download(f'{RELEASE}/{name}', archive_path)
        if archive_path.stat().st_size != entry['bytes'] or checksum(archive_path) != entry['sha256']:
            raise ValueError(f'Archive checksum mismatch for {name}')
        records = {item['path']: item for item in entry['files']}
        with ZipFile(archive_path) as archive:
            members = archive.infolist()
            member_names = [item.filename for item in members]
            if len(set(member_names)) != len(member_names) or not records.keys() <= set(member_names):
                raise ValueError(f'Archive file list mismatch for {name}')
            for member in members:
                relative = PurePosixPath(member.filename)
                expected = records.get(member.filename)
                base = destination if expected else cache / 'notices' / archive_path.stem
                target = base.joinpath(*relative.parts).resolve()
                if (relative.is_absolute() or '..' in relative.parts
                        or '\\' in member.filename or ':' in member.filename
                        or not target.is_relative_to(destination)
                        or (member.external_attr >> 16) & 0o170000 == 0o120000):
                    raise ValueError(f'Unsafe archive member {member.filename!r}')
                if member.is_dir():
                    continue
                if expected and member.file_size != expected['bytes']:
                    raise ValueError(f'Unexpected file size for {member.filename}')
                with archive.open(member) as source:
                    digest = hashlib.file_digest(source, 'sha256').hexdigest()
                if expected and digest != expected['sha256']:
                    raise ValueError(f'File checksum mismatch for {member.filename}')
                if target.exists():
                    if not target.is_file() or checksum(target) != digest:
                        raise FileExistsError(f'{target} differs from the backup. Restore into a fresh clone.')
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                temporary = target.with_suffix(target.suffix + '.restore-part')
                with archive.open(member) as source, temporary.open('wb') as output:
                    shutil.copyfileobj(source, output, length=1024 * 1024)
                if checksum(temporary) != digest:
                    raise ValueError(f'Restored checksum mismatch for {member.filename}')
                temporary.replace(target)
        archive_path.unlink()
        print(f'Verified and restored {number}/{len(manifest["archives"])} archives.', flush=True)
    print('Spanish datasets and experiment assets restored. Install project dependencies to use them.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--destination', type=Path, default=Path.cwd(), help='Fresh LocalVoice checkout directory.')
    arguments = parser.parse_args()
    restore(arguments.destination)
