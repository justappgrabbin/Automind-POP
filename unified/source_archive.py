"""Inspect Model Weaver project ZIPs without extracting or running their contents."""
import base64
import binascii
from hashlib import sha256
from io import BytesIO
import json
import re
import stat
from zipfile import BadZipFile, ZIP_DEFLATED, ZIP_STORED, ZipFile

MAX_ZIP=750_000
MAX_TEXT=200_000
MAX_WORKSPACE=210_000
SAFE_PART=re.compile(r"[A-Za-z0-9_.@+ -]{1,84}")
FORBIDDEN={"__proto__", "constructor", "prototype", ".git", ".env"}


def archive_action(value):
    b64=value.get("archive")
    if not isinstance(b64,str) or len(b64)>1_000_000:
        raise ValueError("Choose a project ZIP up to 750 KB.")
    try:
        raw=base64.b64decode(b64,validate=True)
        if len(raw)>MAX_ZIP:
            raise ValueError("Choose a project ZIP up to 750 KB.")
        archive_digest=sha256(raw).hexdigest()
        files={}
        preview=[]
        names=set()
        expanded=0
        with ZipFile(BytesIO(raw)) as z:
            entries=z.infolist()
            if len(entries)>150:
                raise ValueError("Choose a project ZIP with at most 150 entries.")
            for entry in entries:
                name=entry.orig_filename
                path=name.rstrip("/") if entry.is_dir() else name
                parts=path.split("/")
                if (name!=entry.filename or len(path)>240 or not 1<=len(parts)<=14 or
                    any(not SAFE_PART.fullmatch(part) or part!=part.strip() or part in (".","..") or part.casefold() in FORBIDDEN
                        or part.casefold().startswith(".env.") for part in parts)):
                    raise ValueError("Archive contains an unsafe path or a credential/config folder. Choose a source-only ZIP.")
                key=path.casefold()
                if key in names:
                    raise ValueError("Archive contains duplicate or ambiguous paths.")
                names.add(key)
                mode=stat.S_IFMT(entry.external_attr>>16)
                if mode not in (0,stat.S_IFREG,stat.S_IFDIR):
                    raise ValueError("Archive contains a link or unsupported special file.")
                if entry.is_dir():
                    continue
                record={"path":path,"bytes":entry.file_size}
                if entry.flag_bits&1 or entry.compress_type not in (ZIP_STORED,ZIP_DEFLATED) or entry.file_size>MAX_TEXT:
                    record["reason"]="Encrypted, unsupported compression, or over 200 KB"
                elif expanded+entry.file_size>3_000_000:
                    record["reason"]="Beyond the archive's expanded review budget"
                else:
                    expanded+=entry.file_size
                    with z.open(entry) as member:
                        content=member.read(MAX_TEXT+1)
                    if len(content)!=entry.file_size:
                        raise ValueError("An archive entry does not match its declared size.")
                    try:
                        decoded=content.decode("utf-8")
                        if "\0" in decoded:
                            raise UnicodeError()
                    except UnicodeError:
                        record["reason"]="Not plain UTF-8 source"
                    else:
                        digest=sha256(content).hexdigest()
                        record["sha256"]=digest
                        files[path]=(decoded,digest,len(content))
                preview.append(record)
        if value["action"]=="archive-preview":
            return {"archiveSha256":archive_digest,"files":preview}
        if value.get("approved") is not True or value.get("archiveSha256")!=archive_digest:
            raise ValueError("Review this exact archive before creating a workspace.")
        selection=value.get("selected")
        if not isinstance(selection,dict) or not selection or len(selection)>50:
            raise ValueError("Select between one and 50 reviewed text files.")
        chosen=[]
        total=0
        for path,digest in selection.items():
            if path not in files or files[path][1]!=digest:
                raise ValueError("The selected file does not match its reviewed fingerprint.")
            decoded,_,size=files[path]
            total+=size
            chosen.append({"path":path,"content":decoded})
        name=value.get("name")
        if not isinstance(name,str) or not name.strip() or len(name)>160 or total>MAX_WORKSPACE:
            raise ValueError("Name the new workspace and keep selected text within 210 KB.")
        worker={"action":"archive-workspace","name":name.strip(),"files":chosen}
        if len(json.dumps(worker,ensure_ascii=False).encode())>1_400_000:
            raise ValueError("Selected archive content is too large.")
        return worker
    except (binascii.Error, BadZipFile, NotImplementedError, RuntimeError) as exc:
        raise ValueError("Cannot read this project ZIP safely.") from exc
