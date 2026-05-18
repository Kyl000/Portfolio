#include <cs50.h>
#include <ctype.h>
#include <stdio.h>
#include <string.h>

int score(string word);

int scores[26] = {1, 3, 3, 2, 1, 4, 2, 4, 1, 8, 5, 1, 3, 1, 1, 3, 10, 1, 1, 1, 1, 4, 4, 8, 4, 10};

int main(void)
{

    int score1 = 0, score2 = 0;
    // Get user inputs
    string word1 = get_string("Player 1: ");
    string word2 = get_string("Player 2: ");
    score1 = score(word1);
    score2 = score(word2);
    // determine winner
    if (score1 > score2)
    {
        printf("Player 1 wins!\n");
    }
    else if (score1 == score2)
    {
        printf("It's a tie!\n");
    }
    else
    {
        printf("Player 2 wins!\n");
    }
}

int score(string word)
{
    int score = 0;
    for (int i = 0, n = strlen(word); i < n; i++)
    {
        //convert to lower case
        char letter = tolower(word[i]);
        //get score and set value for punctuation marks to 0
        if (letter >= 'a' && letter <= 'z')
        {
            score += scores[letter - 'a'];
        }
        else
        {
            score += 0;
        }
    }

    return score;
}
