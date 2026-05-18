#include <cs50.h>
#include <ctype.h>
#include <math.h>
#include <stdio.h>
#include <string.h>

void count(string text);

float l = 0, w = 1, s = 0, index, la, sa;

int main(void)
{
    // get text
    string text = get_string("Enter text: ");
    count(text);
    // solve for index
    la = (l / w) * 100;
    sa = (s / w) * 100;
    index = (0.0588 * la) - (0.296 * sa) - 15.8;
    int level = round(index);
    if (level < 17 && level > 0)
    {
        printf("Grade %i\n", level);
    }
    else if (level < 1)
    {
        printf("Before Grade 1\n");
    }
    else
    {
        printf("Grade 16+\n");
    }
}

void count(string text)
{
    for (int i = 0, n = strlen(text); i < n; i++)
    {
        // determine if character is a letter, space, or punctuation
        char letter = text[i];
        if (isalpha(letter))
        {
            l++;
        }
        else if (isspace(letter))
        {
            w++;
        }
        else if (letter == '.' || letter == '!' || letter == '?')
        {
            s++;
        }
    }
}
