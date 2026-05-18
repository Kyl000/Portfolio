#include <cs50.h>
#include <stdio.h>

int get_sum1(long cc);
int get_sum2(long cc);
void identify(long cc);

int main(void)
{
    long cc = get_long("Number: ");
    int final1 = get_sum1(cc), final2 = get_sum2(cc), final = final1 + final2, test = final % 10;
    if (test == 0)
    {
        identify(cc);
    }
    else
    {
        printf("INVALID\n");
    }
}

void identify(long cc)
{
    long n = cc, i = 2;
    do
    {
        n = cc / 10, i++;
        cc = n;
    }
    while (n > 99);
    if ((n > 50 && n < 56) && (i == 16))
    {
        printf("MASTERCARD\n");
    }
    else if ((n > 39 && n < 50) && (i == 16 || i == 13))
    {
        printf("VISA\n");
    }
    else if ((n == 34 || n == 37) && (i == 15))
    {
        printf("AMEX\n");
    }
    else
    {
        printf("INVALID\n");
    }
}

int get_sum1(long cc)
{
    long n = cc / 10, mult, sum1 = 0;
    for (int i = 0; i < 8; i++)
    {
        long number = n, digit, new_number;
        digit = number % 10, new_number = number / 100;
        n = new_number;
        mult = digit * 2;
        if (mult > 9)
        {
            int extract1 = mult % 10, nextdigit = mult / 10;
            int extract2 = nextdigit % 10;
            mult = extract1 + extract2;
        }
        sum1 = sum1 + mult;
    }
    return sum1;
}

int get_sum2(long cc)
{
    long n = cc, sum2 = 0;
    for (int i = 0; i < 8; i++)
    {
        long number = n, digit, new_number;
        digit = number % 10, new_number = number / 100;
        n = new_number;
        sum2 = sum2 + digit;
    }
    return sum2;
}
