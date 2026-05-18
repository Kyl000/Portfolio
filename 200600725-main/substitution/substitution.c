#include <cs50.h>
#include <ctype.h>
#include <stdio.h>
#include <string.h>

void store_key(string key);
void encrypt(string message);

char pass[26];
// get key from user
int main(void)
{
    string key = get_string("Enter key: ");
    store_key(key);
    printf("key: %c", *pass);
    // get message to encrypt
    string message = get_string("Enter message:");
}

void store_key(string key)
{
    // check if key has 26 characters
    if (strlen(key) == 26)
    {
        for (int i = 0; i < 26; i++)
        {
            // store key
            pass[i] = key[i];
            printf("pass%i: %c\n", i, pass[i]);
        }
    }
}

void encrypt(string message)
{
    for (int i = 0, n = strlen(message); i < n; i++)
    {
        char m[i] = message[i]
        if (isupper(message))
        {
            char e = m[]
        }
    }
}
// check if it has 26 characters

// store 26 characters

// encrypt 26 characters

