# Week 2 Report: Nisarga Shah (nisarga166)

Copy this file to `reports/week2.md` and fill it in as you finish each task.
Write it yourself, in your own words. Do not paste AI-written text.
It is about your experience, not about being right. Failed attempts are welcome, and so is "I asked AI to explain X".
A few honest lines per question is enough.

## Setup
- Laptop OS (and WSL or Colab?): WSL (Ubuntu) in Windows OS
- Ollama model I used: qwen3.5:4b

## Task 1: Running code safely
1. What I tried first: For the function check_syntax, I tried using compile_cpp function instead of subprocess. 
2. What went wrong or confused me: I was not getting my required output for cpp. All cpp codes with errors passed silently without giving any output.
3. What I did about it (docs, a friend, AI): I asked Google. I got to know that using compile_cpp method returned me error lines like this, "/tmp/tmp8x9a2b/main.cpp:7:23: error:...." instead of the error lines: "<stdin>:7:23: error:..." and my code split the lines on "<stdin>". Hence I was not able to get the required output. 
4. One thing I understand now: Different methods return different output messages. Hence we should strictly follow the docstring methods instead of taking any similar looking function from the file. This would avoid any unwanted errors. 

## Task 2: The bug set
1. What I tried first: 1) I was trying to run_code on each item of problem.samples.
                       2) I was comparing the sample's stored answer to the reference answer. Both of the above in check_correct(). 
             
3. What went wrong or confused me: 1) I was getting a KeyError as the item in problem samples did not contain any code which I was trying to fetch.
                                   2) I was not getting my required output.
4. What I did about it (docs, a friend, AI): 1) As I saw that it was a KeyError, I tried exploring the Problem dataclass. There I saw that it supported only two keys - input and output when problem.samples was called. I saw it from tutor/problems.py.
2) I ran the entry's code and compared it with the reference answer. The run_code instance took entry's code and language but took the input text from the item in problem.samples. For this, I had to use some Google help because at first I was not able to figure that I was comparing two equivalent things. It was a common sense mistake. 

6. One thing I understand now: We should always check the documentation for any class's function or method before assuming anything. 

## Task 3: The stress tester
1. What I tried first:
2. What went wrong or confused me:
3. What I did about it (docs, a friend, AI):
4. One thing I understand now:

## Task 4: The speed checker
1. What I tried first:
2. What went wrong or confused me:
3. What I did about it (docs, a friend, AI):
4. One thing I understand now:

## Task 5: The tutor's brain
1. What I tried first:
2. What went wrong or confused me:
3. What I did about it (docs, a friend, AI):
4. One thing I understand now:

## Task 6: Measuring the tutor
1. What I tried first:
2. What went wrong or confused me:
3. What I did about it (docs, a friend, AI):
4. One thing I understand now:
