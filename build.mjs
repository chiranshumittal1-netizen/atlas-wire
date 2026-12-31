import {execFileSync} from 'node:child_process'
execFileSync('python3',['desk.py'],{stdio:'inherit'})

if (process.env.SITE_URL) {
  execFileSync('python3', ['blog_publish.py'], {stdio:'inherit'})
  execFileSync('python3', ['war_room_policy.py'], {stdio:'inherit'})
  execFileSync('python3', ['search_desk.py'], {stdio:'inherit'})
}
