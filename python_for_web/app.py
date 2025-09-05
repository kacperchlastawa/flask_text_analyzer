from flask import Flask,render_template, request,redirect,url_for,session,flash
import re
import os #operating sys module
import matplotlib.pyplot as plt

app = Flask(__name__)
app.secret_key = 'twoj_super_tajny_klucz'  

@app.route('/') 
def home():
    techs = ['Html','Css','Flask','Python']
    name = '30 days of Python'
    return render_template('home.html',techs = techs,name = name,title = 'Home')

@app.route('/about')
def about():
    name = '30 days of programming'
    return render_template('about.html',name = name,title = 'About us')

@app.route('/result', methods = ['GET'])
def result():
    analysis = session.get('analysis', None)
    return render_template('result.html',analysis = analysis)
@app.route('/post',methods = ['GET','POST'])
def post():
    name = 'Text analyzer'
    if request.method == 'GET':
        return render_template('post.html',name = name,title = name)
    if request.method == 'POST':
        content = request.form['content']
        analysis = txt_analyzer(content)
        session['analysis'] = analysis
        return redirect(url_for('result'))
@app.route('/upload', methods=['GET', 'POST'], endpoint='upload')
def upload_file():
    if request.method == 'POST':
        file = request.files.get('file')
        if not file:
            flash("No file selected", "warning")
            return redirect(request.url)
        if file.filename.endswith('.txt'):
            content = file.read().decode('utf-8')
            analysis = txt_analyzer(content)  

            return render_template('result.html', analysis=analysis, name="30DaysOfPython")
        else:
            flash("Only .txt files are allowed", "danger")
            return redirect(request.url)

    return render_template('upload.html', title="Upload File")

def txt_analyzer(txt):
    sentences_count = count_sentences(txt)
    average_word_count_in_sentence = avg_word_count_in_sentence(txt)
    original_txt = remove_punctuation(txt)
    txt = original_txt.lower().strip().split()
    words = len(txt)
    longest_word = max(txt, key=len) if txt else ""
    shortest_word = min(txt, key=len) if txt else ""
    characters = len(''.join(txt))
    freq_word = {word: txt.count(word) for word in set(txt)}
    max_temp= sorted(freq_word.items(), key=lambda x: x[1], reverse=True)
    max_freq = max_temp[0] if max_temp else ("", 0)
    variety = var_txt(txt)
    average_word_len = avg_word_len(txt)
    pie_chart_file = generate_pie_chart(freq_word)
    return {
        'Total number of words': words,
        'Number of character': characters,
        'max_frequency': max_freq,
        'variety': variety,
        'frequency': freq_word,
        'average_word_length': average_word_len,
        'sentences_count': sentences_count,
        'longest_word': longest_word,
        'shortest_word': shortest_word,
        'average_word_count_in_sentence': average_word_count_in_sentence,
        'pie_chart': pie_chart_file}
def var_txt(txt):
    return len(set(txt))/len(txt)
def remove_punctuation(txt):
    return re.sub(r'[^\w\s]', '', txt)
def avg_word_len(txt):
    total_length = sum(len(word) for word in txt)
    return total_length / len(txt) if txt else 0
def count_sentences(txt):
    sentences = re.split(r'[.!?]+', txt.strip())
    sentences = [s for s in sentences if s.strip()]
    return len(sentences)
def avg_word_count_in_sentence(txt):
    sentences = re.split(r'[.!?]+', txt.strip())
    sentences = [s for s in sentences if s.strip()]
    total_words = sum(len(remove_punctuation(sentence).split()) for sentence in sentences)
    return total_words / len(sentences) if sentences else 0
def generate_pie_chart(frequency):
    sorted_words = sorted(frequency.items(), key=lambda x: x[1], reverse=True)[:10]
    if not sorted_words:
        return None  

    labels, counts = zip(*sorted_words)

    plt.figure(figsize=(6,6))
    plt.pie(counts, labels=labels, autopct='%1.1f%%', startangle=90, colors=plt.cm.tab20.colors)
    plt.title("Top 10 najczęstszych słów")
    plt.tight_layout()

    basedir = os.path.abspath(os.path.dirname(__file__))
    static_dir = os.path.join(basedir, "static")
    os.makedirs(static_dir, exist_ok=True)

    path = os.path.join(static_dir, "pie_chart.png")
    plt.savefig(path)
    plt.close()
    return "pie_chart.png"
if __name__ == '__main__':

    port = int(os.environ.get("PORT",5000)) 
    app.run(debug=True,host='0.0.0.0',port= port)   
