import os
import sys
import argparse
from termcolor import colored  

CYBERPUNK_BANNER = r"""
   _____ _     _ _   _ _____  _____ 
  / ____| |   | | \ | |  __ \|  __ \
 | |    | |   | |  \| | |__) | |__) |
 | |    | |   | | . ` |  ___/|  _  / 
 | |____| |___| | |\  | |    | | \ \
  \_____|_____|_|_| \_|_|    |_|  \_\
                                     
Code Line Counter v1.0
"""

IGNORED_DIRS = {'vendor', 'node_modules', '.git', 'venv', '__pycache__', 'build', 'dist', 'egg-info',"preview","extensions","testmun","testcalistay","testt"}

CODE_EXTENSIONS = {
    '.py', '.js', '.java', '.cpp', '.c', '.h', '.rb', '.go', '.rs', '.ts', '.html', '.css', '.sh',
    '.php', '.kt', '.swift', '.cs', '.sql', '.r', '.pl', '.yml', '.json', '.md', '.xml'
}

COMMENT_STYLES = {
    '.py': {'single': ['#'], 'multi_open': None, 'multi_close': None},
    '.rb': {'single': ['#'], 'multi_open': '=begin', 'multi_close': '=end'},
    '.pl': {'single': ['#'], 'multi_open': None, 'multi_close': None},
    '.sh': {'single': ['#'], 'multi_open': None, 'multi_close': None},
    '.yml': {'single': ['#'], 'multi_open': None, 'multi_close': None},
    
    '.js': {'single': ['//'], 'multi_open': '/*', 'multi_close': '*/'},
    '.ts': {'single': ['//'], 'multi_open': '/*', 'multi_close': '*/'},
    '.java': {'single': ['//'], 'multi_open': '/*', 'multi_close': '*/'},
    '.cpp': {'single': ['//'], 'multi_open': '/*', 'multi_close': '*/'},
    '.c': {'single': ['//'], 'multi_open': '/*', 'multi_close': '*/'},
    '.h': {'single': ['//'], 'multi_open': '/*', 'multi_close': '*/'},
    '.cs': {'single': ['//'], 'multi_open': '/*', 'multi_close': '*/'},
    '.kt': {'single': ['//'], 'multi_open': '/*', 'multi_close': '*/'},
    '.swift': {'single': ['//'], 'multi_open': '/*', 'multi_close': '*/'},
    '.go': {'single': ['//'], 'multi_open': '/*', 'multi_close': '*/'},
    '.rs': {'single': ['//'], 'multi_open': '/*', 'multi_close': '*/'},
    '.php': {'single': ['//', '#'], 'multi_open': '/*', 'multi_close': '*/'},
    
    '.html': {'single': None, 'multi_open': '<!--', 'multi_close': '-->'},
    '.css': {'single': None, 'multi_open': '/*', 'multi_close': '*/'},
    '.xml': {'single': None, 'multi_open': '<!--', 'multi_close': '-->'},
    '.md': {'single': None, 'multi_open': '<!--', 'multi_close': '-->'},
    
    '.sql': {'single': ['--'], 'multi_open': '/*', 'multi_close': '*/'},
    '.r': {'single': ['#'], 'multi_open': None, 'multi_close': None},
    
    '.json': {'single': None, 'multi_open': None, 'multi_close': None},
}

def is_comment_line(line, ext, in_multi_comment, style):
    stripped = line.strip()
    if not stripped:
        return False, in_multi_comment  
    
    single = style.get('single')
    multi_open = style.get('multi_open')
    multi_close = style.get('multi_close')
    
    if in_multi_comment:
        if multi_close and multi_close in stripped:
            in_multi_comment = False
        return True, in_multi_comment
    
    if single and any(stripped.startswith(s) for s in single):
        return True, in_multi_comment
    
    if multi_open and stripped.startswith(multi_open):
        if multi_close and multi_close in stripped.split(multi_open, 1)[1]:
            return True, False
        else:
            in_multi_comment = True
            return True, in_multi_comment
    
    if multi_close and stripped.startswith(multi_close):
        return True, False
    
    return False, in_multi_comment

def count_lines_in_file(file_path):
    ext = os.path.splitext(file_path)[1].lower()
    style = COMMENT_STYLES.get(ext, {'single': ['#', '//'], 'multi_open': '/*', 'multi_close': '*/'})  
    
    total_lines = 0
    blank_lines = 0
    comment_lines = 0
    code_lines = 0
    in_multi_comment = False
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                total_lines += 1
                stripped = line.strip()
                
                if not stripped:
                    blank_lines += 1
                    continue
                
                is_comment, in_multi_comment = is_comment_line(line, ext, in_multi_comment, style)
                if is_comment:
                    comment_lines += 1
                else:
                    code_lines += 1  
    except UnicodeDecodeError:
        print(colored(f"Uyarı: {file_path} dosyası okunamadı (ikili dosya olabilir).", 'yellow'))
        return 0, 0, 0, 0
    except Exception as e:
        print(colored(f"Hata: {file_path} - {e}", 'red'))
        return 0, 0, 0, 0
    
    return total_lines, blank_lines, comment_lines, code_lines

def scan_directory(directory):
    total_total = 0
    total_blank = 0
    total_comment = 0
    total_code = 0
    file_count = 0
    
    for root, dirs, files in os.walk(directory):
        dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]
        
        for file in files:
            if os.path.splitext(file)[1].lower() in CODE_EXTENSIONS:
                file_path = os.path.join(root, file)
                tt, bl, cm, cd = count_lines_in_file(file_path)
                total_total += tt
                total_blank += bl
                total_comment += cm
                total_code += cd
                file_count += 1
                print(colored(f"{file_path}: Toplam {tt}, Boş {bl}, Yorum {cm}, Kod {cd}", 'cyan'))
    
    return total_total, total_blank, total_comment, total_code, file_count

def main():
    parser = argparse.ArgumentParser(description='kod satır sayacı.')
    parser.add_argument('directory', type=str, help='Tarama yapılacak klasör yolu')
    
    args = parser.parse_args()
    
    if not os.path.isdir(args.directory):
        print(colored("Hata: Belirtilen yol bir klasör değil!", 'red'))
        sys.exit(1)
    
    print(colored(CYBERPUNK_BANNER, 'green'))
    
    print(colored(f"Tarama başlıyor: {args.directory}", 'magenta'))
    print(colored("-" * 50, 'blue'))
    
    total, blank, comment, code, files = scan_directory(args.directory)
    
    print(colored("-" * 50, 'blue'))
    print(colored(f"Toplam Dosya: {files}", 'yellow'))
    print(colored(f"Toplam Satır: {total}", 'green'))
    print(colored(f"Boş Satır: {blank}", 'white'))
    print(colored(f"Yorum Satırı: {comment}", 'red'))
    print(colored(f"Kod Satırı: {code}", 'cyan'))

if __name__ == "__main__":
    main()