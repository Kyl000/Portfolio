#include <cs50.h>
#include <stdio.h>

void print_brick(int height);
void print_space(int height);
int get_positive_int(void);

int main(void)
{
    int height = get_positive_int();
    for (int i = height - 1, j = 1; i > -1; i--, j++)
    {
        print_space(i);
        print_brick(j);
        print_space(2);
        print_brick(j);
        printf("\n");
    }
}

int get_positive_int(void)
{
    int n;
    do
    {
        n = get_int("Pyramid height? ");
    }
    while (n < 1);
    return n;
}

void print_space(int height)
{
    for (int i = height; i > 0; i--)
    {
        printf(" ");
    }
}

void print_brick(int height)
{
    for (int i = 0; i < height; i++)
    {
        printf("#");
    }
}
