"""Render selected fields from TicketPilot runs. No desktop or credentials are recorded."""
import contextlib, io, json, os, subprocess, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from main import Groq, ask, load_dotenv

def collect(order, client):
    with contextlib.redirect_stdout(io.StringIO()) as buf:
        answer = ask(client, "Check order " + order)
    raw, result = buf.getvalue().split("2. Python tool result")
    response = json.loads(raw.split("1. First API response")[1])
    call = response["choices"][0]["message"]["tool_calls"][0]
    print(raw, result, answer)
    if not answer.startswith("3. Verified AI answer:"):
        raise ValueError("No verified AI answer. Check the terminal and try again.")
    return (order, call["function"]["name"], json.loads(call["function"]["arguments"])["order_id"],
            json.loads(result)["status"], answer.split(": ",1)[1])

def render(rows, offline, ffmpeg):
    mint, white, grey, sky = "#58E6BF","#F4F8FF","#B2C1D7","#94BCFF"
    def font(n,kind):
        if os.name=="nt":
            f=Path(os.environ["WINDIR"])/"Fonts"/["arial.ttf","arialbd.ttf","consola.ttf"][kind]
        else:
            f=["/usr/share/fonts/truetype/artifacts/inter/Inter_400Regular.ttf",
               "/usr/share/fonts/truetype/artifacts/inter/Inter_700Bold.ttf",
               "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"][kind]
        return ImageFont.truetype(str(f),n)
    def label(y,s,size=40,c=white,k=1,x=72,width=936):
        while d.textlength(s,font=font(size,k))>width: size-=1
        d.text((x,y),s,font=font(size,k),fill=c,anchor="lt")
    target="TicketPilot-Offline.mp4" if offline else "TicketPilot-Live.mp4"
    with tempfile.TemporaryDirectory() as folder:
        frames=[]
        for index,(order,name,arg,status,answer) in enumerate(rows):
            for step in range(4):
                im=Image.new("RGB",(1080,1080),"#091324")
                d=ImageDraw.Draw(im)
                d.rounded_rectangle((72,63,130,121),13,fill=mint)
                d.line([(87,91),(97,102),(116,81)],"#091324",7)
                label(72,"TicketPilot",43,x=152)
                label(83,"SKILLME   /   WEEK 01",25,grey,2,685)
                label(170,"OFFLINE TEST   /   SIMULATED GROQ REPLIES" if offline else "GROQ API   /   RECORDED OUTPUT",30,mint,2)
                label(246,"Check order "+order,72)
                d.rounded_rectangle((72,365,1008,817),26,fill="#12243D",outline="#2C4262",width=2)
                label(412,"01   TOOL CALL",29,sky,2,115)
                label(471,name if step else "Waiting for tool request...",42,white,2,115,850)
                if step:
                    label(537,json.dumps({"order_id":arg}),36,mint,2,115)
                d.line((115,620,965,620),"#354966",2)
                label(659,"02   PYTHON LOOKUP",29,sky,2,115)
                label(718,status if step>=2 else "Pending",47,(mint if not index else "#FFCB83") if step>=2 else grey,x=115)
                if step==3:
                    label(865,"03   CHECKED REPLY",28,sky,2)
                    label(919,answer,50)
                else:
                    label(873,["The question contains one order ID.","Python checks the function name and ID.","The tool result goes back with the call ID."][step],39,grey,0)
                for j in range(8):
                    x=72+j*118
                    d.rectangle((x,1022,x+105,1029),mint if j<=index*4+step else "#263A55")
                file=Path(folder)/f"slide{len(frames)}.png"
                im.save(file)
                frames.extend([f"file '{file.name}'",f"duration {[3,6,5,6][step]}"])
        frames.append(f"file '{file.name}'")
        (Path(folder)/"list.txt").write_text("\n".join(frames)+"\n",encoding="ascii")
        subprocess.run([ffmpeg,"-loglevel","error","-y","-f","concat","-i","list.txt","-vf","fps=25",
                        "-t","40","-c:v","libx264","-pix_fmt","yuv420p","-movflags","+faststart",
                        str(Path(target).resolve())],cwd=folder,check=True)
    print("Saved",target)

if __name__=="__main__":
    import imageio_ffmpeg
    load_dotenv(Path(__file__).with_name(".env"))
    if not os.getenv("GROQ_API_KEY"):
        raise SystemExit("Add your Groq key in .env first.")
    client=Groq(timeout=30)
    render([collect(i,client) for i in ("A123","X999")],False,imageio_ffmpeg.get_ffmpeg_exe())
