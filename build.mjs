import {execFileSync} from 'node:child_process'
execFileSync('python3',['desk.py'],{stdio:'inherit'})
